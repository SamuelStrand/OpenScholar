# Digital Public Goods self-assessment

OpenScholar uses the [Digital Public Goods Standard](https://www.digitalpublicgoods.net/standard/) as a self-assessment reference. It is a potential candidate. It has no official DPG recognition. The project aims to improve discovery and does not yet measure effects on student participation.

| Indicator | Requirement and project evidence | Status | Remaining work |
| --- | --- | --- | --- |
| 1. SDG relevance | Account-free discovery supports access to tertiary education and inclusion, aligned with targets 4.3 and 10.2. See [product scope](PRODUCT.md) | Implemented | Evaluate discovery outcomes |
| 2. Open licenses | [MIT for code](../LICENSE) and [CC0 for original demo metadata](../data/LICENSE) grant reuse terms | Implemented | Review the rights on future imports |
| 3. Clear ownership | [Team](TEAM.md) and [governance](../GOVERNANCE.md) describe project ownership and responsibility. Source attribution identifies external providers | Implemented | Keep contribution and rights records current |
| 4. Platform independence | [Compose and setup](../README.md) use standard services and require no proprietary hosting or accounts | Implemented | Recheck clean installs before release |
| 5. Documentation | [Architecture](ARCHITECTURE.md), [API](API.md), setup and handoff describe use, development and maintenance | Implemented | Review docs after Phase B changes |
| 6. Extract non-personal data | The REST API exposes paged public metadata. Dedicated downloads are specified in the [backlog](BACKLOG.md) | Partially Implemented | Build CSV/JSON downloads with license and attribution information |
| 7. Privacy and applicable laws | No browsing accounts or app analytics. Practices and responsibilities appear in the [privacy policy](../PRIVACY.md) | Requires Verification | Legal and deployment-specific review |
| 8. Standards and best practices | REST, OpenAPI, UTC timestamps, accessible native controls and CI quality checks support interoperability | Partially Implemented | Complete accessibility review and operational verification |
| 9. Do No Harm | Scope and safeguards summarized below | Partially Implemented | Conduct a release review and implement community controls |

## Do No Harm

- Data privacy and security. Phase A avoids reader accounts and scopes API output to public catalog fields. Request bounds, HTTP(S) links, input validation, and dependency checks reduce risks. Review TLS, retention and operational access before public hosting. Phase B must protect submitter data.
- Inappropriate or misleading content. Published-only queries, visible demo labels, verification status and source links provide context. Maintainers can handle corrections through the [data policy](../DATA_POLICY.md). Community moderation and abuse controls are Phase B work.
- Harmful interactions. Phase A has no chat, comments or public user profiles. [Conduct reporting](../CODE_OF_CONDUCT.md) applies to project collaboration. Reassess abuse and harassment risks when submissions are available.
