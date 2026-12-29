# Architecture diagrams

The [overview](../../README.md#architecture) distinguishes tested paths from pending integrations. This catalog covers the wider design, including optional components.

Edit [source.json](source.json) and run `python scripts/generate_diagrams.py` from the repository root. The generator reuses the vector symbols in the checked-in SVGs. Keep those files in place. Export `high-level.svg` to `high-level.png` at 2400 pixels wide after changing the overview.

Symbols from [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/), July 2026. These independent designs are maintained by Griffin IT Consulting.

- High-level architecture · [SVG](high-level.svg) · [Mermaid](high-level.mmd)
- AWS infrastructure · [SVG](aws-infrastructure.svg) · [Mermaid](aws-infrastructure.mmd)
- DevSecOps pipeline · [SVG](devsecops-pipeline.svg) · [Mermaid](devsecops-pipeline.mmd)
- Software supply chain · [SVG](software-supply-chain.svg) · [Mermaid](software-supply-chain.mmd)
- Identity and OIDC · [SVG](identity-oidc.svg) · [Mermaid](identity-oidc.mmd)
- Installation and configuration · [SVG](installation-flow.svg) · [Mermaid](installation-flow.mmd)
- Deployment and recovery · [SVG](deployment-rollback.svg) · [Mermaid](deployment-rollback.mmd)
- Product integration · [SVG](product-integration.svg) · [Mermaid](product-integration.mmd)
