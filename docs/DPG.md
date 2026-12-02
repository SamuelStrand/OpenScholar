# Digital Public Goods self-assessment

OpenScholar uses the [Digital Public Goods Standard](https://www.digitalpublicgoods.net/standard/) as a self-assessment reference. It is a potential candidate. It has no official DPG recognition. The project aims to improve discovery and does not yet measure effects on student participation.

| Indicator | Requirement and project evidence | Status | Remaining work |
| --- | --- | --- | --- |
| 1. SDG relevance | Account-free discovery supports access to tertiary education and inclusion, aligned with targets 4.3 and 10.2. See [product scope](PRODUCT.md) | Implemented | Evaluate discovery outcomes |
| 2. Open licenses | [MIT for code](../LICENSE) and [CC0 for original demo metadata](../data/LICENSE) grant reuse terms | Implemented | Review the rights on future imports |
| 3. Clear ownership | [Team](TEAM.md) and [governance](../GOVERNANCE.md) describe project ownership and responsibility. Source attribution identifies external providers | Implemented | Keep contribution and rights records current |
| 4. Platform independence | [Compose and setup](../README.md) use standard services and require no proprietary hosting or accounts | Implemented | Recheck clean installs before release |
| 5. Documentation | [Architecture](ARCHITECTURE.md), [API](API.md), setup, demo and operator CLI describe use, development and maintenance | Implemented | Keep docs in step with releases |
| 6. Extract non-personal data | The REST API exposes paged public metadata. `GET /api/v1/export/csv` and `/json` download every published record with CC0 license, attribution and export date. See the [API](API.md) | Implemented | Publish periodic snapshots once hosted |
| 7. Privacy and applicable laws | No browsing accounts or app analytics. Optional submitter email stays private to the CLI and out of exports. Saves stay in the browser. See the [privacy policy](../PRIVACY.md) | Requires Verification | Legal and deployment-specific review, including retention of rejected suggestions |
| 8. Standards and best practices | REST, OpenAPI, UTC timestamps, accessible native controls and CI quality checks support interoperability | Partially Implemented | Complete accessibility review and operational verification |
| 9. Do No Harm | Scope and safeguards summarized below | Partially Implemented | Conduct a release review and implement community controls |

## Do No Harm

- Data privacy and security. Phase A avoids reader accounts and scopes API output to public catalog fields. Request bounds, HTTP(S) links, input validation, and dependency checks reduce risks. Review TLS, retention and operational access before public hosting. Submitter email and moderation notes are only reachable through the operator CLI, and tests check that they stay out of public responses and exports.
- Inappropriate or misleading content. Published-only queries, visible demo labels, verification status and source links provide context. Maintainers can handle corrections through the [data policy](../DATA_POLICY.md). Community suggestions never publish directly. A maintainer reviews each one, approved entries stay unverified until a separate source check, and submissions are rate limited per client with a honeypot.
- Harmful interactions. The application has no chat, comments or public user profiles. Suggestions are not visible to other users. [Conduct reporting](../CODE_OF_CONDUCT.md) applies to project collaboration. Reassess abuse risks if submission volume grows beyond what the in-memory limit and manual review can handle.
