"""Host-side checks of the installable outgoing translator example."""

import runpy
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch


PLUGIN = Path(__file__).resolve().parents[1] / "examples/auto_translate.plugin"


class Params:
    def __init__(self, message=None, caption=None, entities=None):
        self.message = message
        self.caption = caption
        self.entities = entities
        self.retryMessageObject = None


class TextWithEntities:
    def __init__(self, text=None, entities=None):
        self.text = text
        self.entities = [] if entities is None else entities


class ArrayList(list):
    add = list.append


class Provider:
    def __init__(self):
        self.calls = []
        self.callback = None
        self.supported = True

    def isLanguageSupported(self, language):
        return self.supported

    def translate(self, text, source, target, entities, callback):
        self.calls.append((text, source, target, entities))
        self.callback = callback


class AutoTranslateExampleTest(unittest.TestCase):
    def setUp(self):
        self.requests = []
        self.sent = []
        self.errors = []
        self.google = Provider()
        self.yandex = Provider()
        self.settings = {"enabled": True, "language": 0, "provider": 0}
        self.make_module = lambda **attrs: types.SimpleNamespace(**attrs)

        class BasePlugin:
            stop_event = self.make_module(is_set=lambda: False)

            def add_on_send_message_hook(inner):
                pass

            def get_setting(inner, key, default=None):
                return self.settings.get(key, default)

            def log(inner, message):
                pass

        class HookResult:
            def __init__(inner, strategy=None):
                inner.strategy = strategy

        class RequestCallback:
            def __init__(inner, fn):
                inner.run = fn

        class Request:
            def __init__(inner):
                inner.flags = 0
                inner.text = ArrayList()
                inner.to_lang = None

        class Result:
            def __init__(inner, text):
                inner.result = [text]

        self.Result = Result
        tlrpc = self.make_module(TL_messages_translateText=Request,
                                 TL_messages_translateResult=Result,
                                 TL_textWithEntities=TextWithEntities)
        self.tlrpc = tlrpc
        self.modules = {
            "base_plugin": self.make_module(BasePlugin=BasePlugin, HookResult=HookResult,
                                             HookStrategy=self.make_module(CANCEL="cancel")),
            "android_utils": self.make_module(run_on_ui_thread=lambda fn: fn()),
            "client_utils": self.make_module(get_send_messages_helper=lambda account: self,
                                              RequestCallback=RequestCallback),
            "java": self.make_module(dynamic_proxy=lambda interface: object),
            "java.util": self.make_module(ArrayList=ArrayList),
            "org": self.make_module(),
            "org.telegram": self.make_module(),
            "org.telegram.tgnet": self.make_module(TLRPC=tlrpc),
            "org.telegram.messenger": self.make_module(ConnectionsManager=self.make_module(
                getInstance=lambda account: self)),
            "org.telegram.ui": self.make_module(),
            "org.telegram.ui.Components": self.make_module(TranslateAlert2=self.make_module(
                preprocess=lambda source, received: received)),
            "com": self.make_module(),
            "com.exteragram": self.make_module(),
            "com.exteragram.messenger": self.make_module(),
            "com.exteragram.messenger.translator": self.make_module(TranslatorUtils=self.make_module(
                TranslateCallback=object)),
            "com.exteragram.messenger.translator.providers": self.make_module(
                GoogleTranslator=self.make_module(getInstance=lambda: self.google),
                YandexTranslator=self.make_module(getInstance=lambda: self.yandex)),
            "ui": self.make_module(),
            "ui.bulletin": self.make_module(BulletinHelper=self.make_module(
                show_error=self.errors.append)),
            "ui.settings": self.make_module(**{name: lambda *args: args for name in
                                               ("Header", "Selector", "Switch", "Text")}),
        }
        with patch.dict(sys.modules, self.modules):
            plugin = runpy.run_path(str(PLUGIN))
        self.plugin = plugin["OutgoingTranslator"]()
        self.plugin.on_plugin_load()
        self.cancel = self.modules["base_plugin"].HookStrategy.CANCEL

    def sendRequest(self, request, callback):
        self.requests.append((request, callback))

    def sendMessage(self, params):
        self.sent.append((params.message, params.caption, params.entities))
        self.plugin.on_send_message_hook(2, params)

    def test_google_translates_and_resends_without_looping(self):
        params = Params(message="Hello", entities=["bold"])
        self.assertEqual(self.plugin.on_send_message_hook(2, params).strategy, self.cancel)
        self.assertEqual(self.google.calls, [("Hello", "auto", "en", ["bold"])])
        self.assertFalse(self.sent)
        self.google.callback.onSuccess("Bonjour")  # Text-only callback is not enough to retain entities.
        self.assertFalse(self.sent)
        self.google.callback.onSuccess(TextWithEntities("Bonjour", ["translated-bold"]))
        self.assertEqual(self.sent, [("Bonjour", None, ["translated-bold"])])
        self.assertFalse(self.plugin._pending)

    def test_yandex_caption_and_disabled(self):
        self.settings["provider"] = 1
        self.settings["language"] = 30  # Russian
        params = Params(caption="Hello")
        self.assertEqual(self.plugin.on_send_message_hook(2, params).strategy, self.cancel)
        self.assertEqual(self.yandex.calls[0][:3], ("Hello", "auto", "ru"))
        self.yandex.callback.onSuccess(TextWithEntities("Привет"))
        self.assertEqual(self.sent[0][:2], (None, "Привет"))
        self.settings["enabled"] = False
        self.assertIsNone(self.plugin.on_send_message_hook(2, Params(message="Plain")).strategy)

    def test_telegram_uses_sending_account_and_preserves_entities(self):
        self.settings["provider"] = 2
        params = Params(message="Hello", entities=["bold"])
        self.assertEqual(self.plugin.on_send_message_hook(2, params).strategy, self.cancel)
        request, callback = self.requests[0]
        self.assertEqual((request.flags, request.to_lang, request.text[0].entities), (2, "en", ["bold"]))
        callback.run(self.Result(TextWithEntities("Bonjour", ["translated-bold"])), None)
        self.assertEqual(self.sent, [("Bonjour", None, ["translated-bold"])])

    def test_failures_never_send_original(self):
        params = Params(message="Hello")
        self.plugin.on_send_message_hook(2, params)
        self.google.callback.onFailed()
        self.assertFalse(self.sent)
        self.assertTrue(self.errors)
        self.assertFalse(self.plugin._pending)

    def test_skips_retries_and_non_text(self):
        retry = Params(message="Already translated")
        retry.retryMessageObject = object()
        self.assertIsNone(self.plugin.on_send_message_hook(2, retry).strategy)
        self.assertIsNone(self.plugin.on_send_message_hook(2, Params()).strategy)
        self.assertFalse(self.google.calls)

    def test_unload_drops_pending_translation(self):
        self.plugin.on_send_message_hook(2, Params(message="Hello"))
        self.plugin.on_plugin_unload()
        self.google.callback.onSuccess(TextWithEntities("Bonjour"))
        self.assertFalse(self.sent)


if __name__ == "__main__":
    unittest.main()
