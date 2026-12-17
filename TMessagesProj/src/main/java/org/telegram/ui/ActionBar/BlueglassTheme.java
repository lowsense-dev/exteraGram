package org.telegram.ui.ActionBar;

import android.util.SparseIntArray;

import static org.telegram.ui.ActionBar.BlueglassPalette.*;
import static org.telegram.ui.ActionBar.Theme.*;

/** Code-native preset. The upstream Night palette supplies only unmodified feature colors. */
final class BlueglassTheme {
    private static volatile SparseIntArray nightFallback;

    private BlueglassTheme() {}

    static SparseIntArray createColors() {
        SparseIntArray fallback = nightFallback;
        if (fallback == null) {
            // No new .attheme file, local preference or network fetch for Blueglass itself.
            fallback = Theme.getThemeFileValues(null, "night.attheme", null);
            nightFallback = fallback;
        }
        SparseIntArray colors = fallback.clone();  // Theme mutates its own instance, never the baseline.
        colors.delete(key_wallpaperFileOffset);
        set(colors, WALLPAPER_TOP,
                key_chat_wallpaper);
        set(colors, WALLPAPER_BOTTOM,
                key_chat_wallpaper_gradient_to1);
        set(colors, HEADER,
                key_actionBarDefault, key_actionBarDefaultArchived, key_glass_targetMainTopPanel);
        set(colors, SURFACE,
                key_windowBackgroundWhite, key_windowBackgroundGray, key_dialogBackgroundGray,
                key_chat_emojiPanelBackground);
        set(colors, SURFACE_RAISED,
                key_actionBarDefaultSubmenuBackground, key_actionBarActionModeDefault, key_dialogBackground,
                key_glass_targetMainTabs);
        set(colors, DIVIDER,
                key_divider, key_actionBarDefaultSubmenuSeparator, key_chat_emojiPanelShadowLine);
        set(colors, TEXT,
                key_windowBackgroundWhiteBlackText, key_dialogTextBlack, key_actionBarDefaultTitle,
                key_actionBarDefaultArchivedTitle, key_actionBarDefaultIcon, key_actionBarDefaultArchivedIcon,
                key_actionBarDefaultSearch, key_actionBarDefaultSubmenuItem, key_actionBarActionModeDefaultIcon,
                key_chat_messageTextIn, key_chat_messageTextOut, key_chat_messagePanelText,
                key_chat_messagePanelIcons, key_chats_name, key_chats_nameArchived,
                key_chats_secretName, key_chat_topPanelTitle, key_chat_serviceText,
                key_chat_inReplyMessageText, key_chat_outReplyMessageText, key_chat_inTimeSelectedText,
                key_chat_outTimeSelectedText, key_glass_defaultIcon, key_glass_defaultText,
                key_glass_tabUnselected, key_dialogButton);
        set(colors, SECONDARY,
                key_windowBackgroundWhiteGrayText, key_windowBackgroundWhiteGrayText2, key_windowBackgroundWhiteGrayText3,
                key_windowBackgroundWhiteGrayText4, key_windowBackgroundWhiteGrayText5, key_windowBackgroundWhiteGrayText6,
                key_windowBackgroundWhiteGrayText7, key_windowBackgroundWhiteGrayText8, key_windowBackgroundWhiteHintText,
                key_windowBackgroundWhiteGrayIcon, key_dialogTextGray, key_dialogTextGray2,
                key_dialogTextGray3, key_dialogTextGray4, key_actionBarDefaultSubtitle,
                key_actionBarDefaultSearchPlaceholder, key_chat_messagePanelHint, key_chats_message,
                key_chats_messageArchived, key_chats_message_threeLines, key_chats_date,
                key_chats_date_bold, key_chats_muteIcon, key_chat_replyPanelClose,
                key_chat_topPanelMessage, key_chat_emojiPanelIcon, key_chat_emojiBottomPanelIcon);
        set(colors, IN_TIMESTAMP,
                key_chat_inTimeText, key_chat_inAdminText, key_chat_inSentClock,
                key_chat_inSentClockSelected, key_chat_inViews, key_chat_inViewsSelected);
        set(colors, OUT_TIMESTAMP,
                key_chat_outTimeText, key_chat_outAdminText, key_chat_outSentClock,
                key_chat_outSentClockSelected, key_chat_outViews, key_chat_outViewsSelected);
        set(colors, ACCENT,
                key_windowBackgroundWhiteBlueText, key_windowBackgroundWhiteBlueText2, key_windowBackgroundWhiteBlueText3,
                key_windowBackgroundWhiteBlueText4, key_windowBackgroundWhiteBlueText5, key_windowBackgroundWhiteBlueText6,
                key_windowBackgroundWhiteBlueText7, key_windowBackgroundWhiteBlueHeader, key_windowBackgroundWhiteBlueIcon,
                key_dialogTextBlue, key_dialogTextBlue2, key_actionBarTabActiveText,
                key_actionBarTabLine, key_chat_messagePanelCursor, key_chat_messagePanelSend, key_chat_replyPanelName,
                key_chat_replyPanelIcons, key_chat_emojiPanelIconSelected, key_chat_emojiPanelStickerPackSelectorLine,
                key_chats_nameMessage, key_chats_nameMessageArchived, key_chats_nameMessage_threeLines,
                key_chats_nameMessageArchived_threeLines, key_chats_attachMessage, key_chats_actionMessage,
                key_chats_sentCheck, key_chats_sentReadCheck, key_chat_outSentCheck,
                key_chat_outSentCheckRead, key_chat_outSentCheckSelected, key_chat_outSentCheckReadSelected,
                key_chats_actionBackground, key_chats_actionPressedBackground, key_chats_unreadCounter,
                key_chats_tabUnreadActiveBackground, key_chats_verifiedBackground, key_glass_tabSelected,
                key_glass_tabSelectedText, key_telegram_color, key_telegram_color_text,
                key_telegram_color_dialogsLogo, key_checkbox);
        set(colors, ON_ACCENT,
                key_chats_unreadCounterText, key_chats_actionIcon, key_chats_verifiedCheck,
                key_checkboxCheck);
        set(colors, ERROR,
                key_chats_sentError, key_chats_draft, key_text_RedRegular,
                key_text_RedBold);
        set(colors, POSITIVE,
                key_chat_inGreenCall, key_chat_outGreenCall, key_chats_onlineCircle);
        set(colors, PRESSED,
                key_listSelector, key_actionBarDefaultSelector, key_actionBarDefaultArchivedSelector,
                key_actionBarActionModeDefaultSelector, key_dialogButtonSelector, key_chat_inTextSelectionHighlight,
                key_chat_outTextSelectionHighlight);
        set(colors, SELECTED,
                key_chats_pinnedOverlay, key_chats_tabletSelectedOverlay, key_chat_selectedBackground,
                key_chat_inBubbleSelectedOverlay, key_chat_outBubbleSelectedOverlay);
        set(colors, IN_BUBBLE,
                key_chat_inBubble);
        set(colors, OUT_BUBBLE,
                key_chat_outBubble);
        set(colors, IN_BUBBLE_SELECTED,
                key_chat_inBubbleSelected);
        set(colors, OUT_BUBBLE_SELECTED,
                key_chat_outBubbleSelected);
        set(colors, COMPOSER,
                key_chat_messagePanelBackground, key_chat_goDownButton, key_chat_topPanelBackground);
        set(colors, COMPOSER_EDGE,
                key_chat_messagePanelShadow);
        set(colors, REPLY_LINE,
                key_chat_inReplyLine, key_chat_outReplyLine, key_chat_outReplyLine2,
                key_chat_replyPanelLine);
        set(colors, 0xff486182,
                key_chats_unreadCounterMuted, key_chats_tabUnreadUnactiveBackground);
        set(colors, 0x00000000,
                key_chat_inBubbleShadow, key_chat_outBubbleShadow, key_chat_outBubbleGradient1,
                key_chat_outBubbleGradient2, key_chat_outBubbleGradient3, key_chat_outBubbleGradientAnimated);
        set(colors, 0xb3243653,
                key_chat_serviceBackground);
        set(colors, 0xdc2b476c,
                key_chat_serviceBackgroundSelected);
        set(colors, MESSAGE_LINK, key_chat_messageLinkIn, key_chat_messageLinkOut);
        set(colors, REPLY_NAME, key_chat_inReplyNameText, key_chat_outReplyNameText,
                key_chat_inReplyMediaMessageText, key_chat_outReplyMediaMessageText,
                key_chat_inReplyMediaMessageSelectedText, key_chat_outReplyMediaMessageSelectedText);
        return colors;
    }

    private static void set(SparseIntArray colors, int color, int... keys) {
        for (int key : keys) {
            colors.put(key, color);
        }
    }
}
