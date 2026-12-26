# AWS DevSecOps Platform — proposed pilot

[Español](COMMERCIAL-BRIEF.es.md) · [See the demonstration](README.md) · [Compare the AWS demonstrations](https://github.com/griffin-it-consulting/griffin-it-consulting/blob/main/SOLUTIONS.md)

For teams that use GitHub and want every change to be checked the same way before release.

## What the pilot helps you decide

**What must be checked before a change is accepted, and who approves its release?**

1. We choose one repository.
2. We review its GitHub Actions workflows, permissions and secrets.
3. We show which files would change, without modifying them.
4. We test the changes in a branch and write down who approves each step.

## What you receive

| Deliverable | It is complete when |
| --- | --- |
| Report of problems | Each problem has evidence, a severity and a proposal |
| Proposed changes | They are in a branch and their checks ran on GitHub |
| Approval rules | They state who reviews, who releases and how to roll back |

These are proposed deliverables. Final scope, price and dates are agreed in writing before work starts.

## What I need from you

- Read access to the repository, or a copy.
- The language you use and where the application is released.
- The person who approves changes.

Do not send passwords, access keys or customer data. You keep control of your accounts and authorize every change.

## What is tested and what is not

In GitHub Actions, 12 Python tests on Linux and Windows, the Terraform mock tests and the security scans pass, and the sample container starts and answers. The sample application was also deployed once by hand in the author's AWS account, tested and deleted. Release signing and delivery to AWS from GitHub have not been run. [Validation record](docs/VALIDATION.md)

## What is not included

Developing your application, ongoing operation and release to your AWS account, which is agreed separately.

The pilot does not guarantee savings or compliance with a standard, and it does not include ongoing support or a service-level agreement (SLA). Charges from AWS and other providers belong to the account owner. Commercial use of the code requires a separate agreement.

## Next step

[Contact Emanuel González Michea](https://www.linkedin.com/in/emanuel-gonzalez-michea/) and include which language you use, what fails or worries you today and where your application is released.
