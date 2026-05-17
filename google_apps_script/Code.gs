// Google Apps Script webhook — receives Revolut transactions from Apple Shortcut
// Deploy as: Execute as Me, Who has access: Anyone
// Keep the deployment URL secret — it acts as authentication

function doPost(e) {
  try {
    const data = JSON.parse(e.postData.contents);
    const sheet = SpreadsheetApp.openById("YOUR_SHEET_ID")
                                .getSheetByName("transactions");
    const id = Utilities.getUuid();
    sheet.appendRow([
      id,
      data.date,
      data.description,
      data.amount,
      data.currency     || "EUR",
      data.category     || "Weekly expense",
      data.source       || "Revolut",
      data.entry_method || "auto",
      data.is_checked   || false,
      data.notes        || "",
    ]);
    return ContentService
      .createTextOutput(JSON.stringify({ status: "ok", id: id }))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService
      .createTextOutput(JSON.stringify({ status: "error", message: err.toString() }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}

// Test with:
// curl -X POST YOUR_DEPLOYMENT_URL \
//   -H "Content-Type: application/json" \
//   -d '{"date":"2026-05-17","description":"Lidl","amount":-12.50,"currency":"EUR","category":"Weekly expense","source":"Revolut","entry_method":"auto","is_checked":false,"notes":""}'
