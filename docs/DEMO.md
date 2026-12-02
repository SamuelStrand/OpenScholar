# Demo

1. Start the services, apply migrations and import the example dataset with the [README commands](../README.md).
2. Open the homepage. Browse the public opportunity cards and note their demo labels.
3. Choose a category and country, or use the deadline sort to see upcoming dates first. Toggle expired entries and compare the result count.
4. Search for `Central Asia`. If the demo date has passed, enable Include expired. Copy the catalog address and reopen it to demonstrate URL-driven state.
5. Open the Central Asia Field Research Grant. Show eligibility, funding, the UTC deadline and source attribution.
6. Follow the example application link. The seeded link opens a reserved example page. With the optional official-source fixture, search for Clarendon and follow Official application to the Oxford graduate course directory.
7. Open About to introduce the KBTU project and its DPG self-assessment.

## Phase B (Misha)

8. Import the official dataset as well. Search for `scholarship` and open Global Korea Scholarship. Point out the Unverified badge and the official source link.
9. Press Save on two catalog cards and on the details page. Open Saved: the listings are resolved from the API, but the list lives only in this browser. Clear all.
10. Open Deadlines and move to March 2027. Pick a highlighted day to jump to its agenda entry. Show the separate Rolling applications panel.
11. Open Suggest. Submit an example with a fixed date. Show the receipt, then in a terminal run `python -m app.cli submissions list`, `show <id>` (the email is visible only here), and `approve <id>`. Reload the catalog to see the new unverified listing. Run `approve` again to show it is refused.
12. Run `python -m app.cli verify-opportunity <slug>` and reload the details page to show the Verified badge and timestamp. Demo records cannot be verified.
13. Open Open data and download the CSV. Open it in a spreadsheet and point out the license headers, the demo and verification columns, and that no emails are present.
