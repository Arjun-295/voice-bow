/**
 * VoicePilot Background Service Worker (Manifest V3)
 */

console.log('[VoicePilot] Service worker initialized.');

chrome.runtime.onInstalled.addListener(() => {
  console.log('[VoicePilot] Extension installed.');
});

// Navigation and tab management messages
chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message.action === 'open_url') {
    const url = message.params.url;
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs[0]?.id) {
        chrome.tabs.update(tabs[0].id, { url }, (updatedTab) => {
          const listener = (tabId: number, info: chrome.tabs.TabChangeInfo) => {
            if (tabId === updatedTab?.id && info.status === 'complete') {
              chrome.tabs.onUpdated.removeListener(listener);
              // Wait briefly for content script to settle
              setTimeout(() => {
                chrome.tabs.sendMessage(tabId, { action: 'get_page_state' }, (res) => {
                  sendResponse(res || { success: true });
                });
              }, 1000);
            }
          };
          chrome.tabs.onUpdated.addListener(listener);
        });
      } else {
        chrome.tabs.create({ url }, () => {
          sendResponse({ success: true });
        });
      }
    });
    return true; // async
  }

  if (message.action === 'execute_in_active_tab') {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      const activeTabId = tabs[0]?.id;
      if (!activeTabId) {
        sendResponse({ success: false, error: 'No active tab found' });
        return;
      }
      chrome.tabs.sendMessage(activeTabId, message.payload, (response) => {
        if (chrome.runtime.lastError) {
          sendResponse({ success: false, error: chrome.runtime.lastError.message });
        } else {
          sendResponse(response);
        }
      });
    });
    return true;
  }
});
