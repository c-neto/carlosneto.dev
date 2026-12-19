---
tags: aws, certification, exam-revision
date: "2027-01-02"
category: Cloud
author: Carlos Neto
title: "SAA Revision: The AWS Certified Solutions Architect Associate Exam, Domain by Domain"
description: "My revision notes for the AWS Certified Solutions Architect Associate (SAA-C03) exam, one section per domain, from IAM and VPC security to Multi-AZ, caching, and storage classes, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the AWS Certified Solutions Architect Associate (SAA-C03) exam, one section per domain, from IAM and VPC security to Multi-AZ, caching, and storage classes, with exam cues for each domain."
og:title: "SAA Revision: The AWS Certified Solutions Architect Associate Exam, Domain by Domain"
og:description: "My revision notes for the AWS Certified Solutions Architect Associate (SAA-C03) exam, one section per domain, from IAM and VPC security to Multi-AZ, caching, and storage classes, with exam cues for each domain."
---

*__Publication Date:__ 2027/01/02*

---

# SAA Revision: The AWS Certified Solutions Architect Associate Exam, Domain by Domain

This blog post covers my revision for the AWS Certified Solutions Architect Associate (SAA-C03) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(saa-secure)=
## Design Secure Architectures (30%)

> *Least-Privilege IAM and Private Networks Come Before Any Other Design Choice*

The SAA is a multiple-choice exam about designing architectures on AWS. Most questions describe a scenario and ask for the most secure, resilient, performant, or cheapest option, so the skill is knowing which service fits which requirement. Security is the heaviest domain, and under the [shared responsibility model](https://aws.amazon.com/compliance/shared-responsibility-model/), AWS secures the cloud and you secure what you put in it.

[IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html) controls who can do what. Users and groups are for people, **roles** give temporary credentials to services, applications, and other accounts through STS, and **policies** list allowed and denied actions. An explicit deny always wins, and everything not allowed is denied. [Service control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) (SCPs) in AWS Organizations cap what any identity in an account can do.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": "arn:aws:s3:::reports-bucket/*"
    },
    {
      "Effect": "Deny",
      "Action": "s3:*",
      "Resource": "*",
      "Condition": {"Bool": {"aws:SecureTransport": "false"}}
    }
  ]
}
```

In a [VPC](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html), public subnets route to an internet gateway, and private subnets reach the internet only outbound through a **NAT gateway**. **Security groups** are stateful, allow-only, and attached to instances, while **network ACLs** are stateless, allow and deny, apply to subnets, and are evaluated by rule number. **VPC endpoints** reach AWS services without the internet, gateway endpoints for S3 and DynamoDB, and interface endpoints (PrivateLink) for the rest.

Data is encrypted at rest with [KMS](https://docs.aws.amazon.com/kms/latest/developerguide/overview.html) keys and in transit with TLS certificates from ACM. **Secrets Manager** stores credentials with automatic rotation, and **Parameter Store** stores configuration. S3 Block Public Access and bucket policies protect buckets, and new objects are encrypted with SSE-S3 by default.

Managed services detect and block threats. **WAF** filters HTTP requests on CloudFront and ALB, **Shield** protects against DDoS (Standard is free, Advanced is paid), **GuardDuty** detects threats from logs, **Macie** finds sensitive data in S3, and **Inspector** scans for vulnerabilities. **Cognito** handles sign-in for application users.

**Draw It For Me**

<TODO>

**Key Takeaways**

- An explicit deny wins, and everything not allowed is denied.
- Roles give temporary credentials, and SCPs cap what an account can do.
- Security groups are stateful on instances, and NACLs are stateless on subnets.
- Private subnets go out through a NAT gateway, and VPC endpoints avoid the internet.
- KMS encrypts at rest, and Secrets Manager rotates credentials.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Credentials for EC2 or Lambda | An IAM role, never access keys |
| Cross-account access | Assume a role in the other account |
| Limit every identity in an account | SCP in AWS Organizations |
| Explicit deny versus allow | Deny wins |
| Stateful, instance level, allow only | Security group |
| Stateless, subnet level, allow and deny | Network ACL |
| Outbound internet from a private subnet | NAT gateway in a public subnet |
| S3 or DynamoDB without internet | Gateway endpoint, free |
| Other services without internet | Interface endpoint, PrivateLink |
| Rotate database credentials | Secrets Manager |
| Encryption keys you control | KMS customer managed keys |
| SQL injection and XSS | WAF |
| DDoS | Shield |
| Threat detection | GuardDuty |
| Personal data in S3 | Macie |
| Users of a mobile or web app | Cognito |

**My Doubts**

<TODO>

(saa-resilient)=
## Design Resilient Architectures (26%)

> *Multiple Availability Zones and Decoupled Components Survive a Failure*

Resilient architecture keeps working when a component, an Availability Zone, or a Region fails. A [Region](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/availability-zones.html) has several isolated **Availability Zones** (AZs), so running across at least two AZs survives one going down, and running across Regions survives a regional outage.

An **Elastic Load Balancer** spreads traffic across healthy targets in several AZs. The **ALB** works at layer 7 with path and host routing, the **NLB** at layer 4 with static IPs and very high throughput, and the **GWLB** inserts network appliances. An **Auto Scaling group** replaces unhealthy instances and keeps capacity across AZs.

**RDS Multi-AZ** keeps a synchronous standby in another AZ and fails over automatically, while **read replicas** are asynchronous copies that scale reads and can be promoted. **Aurora** keeps six copies across three AZs, and Aurora Global Database and DynamoDB global tables replicate across Regions.

**Decoupling** puts a queue or a topic between components, so one failing doesn't take down the other. **SQS** buffers messages, **SNS** fans one message out to many subscribers, and **EventBridge** routes events by rules. Let's see the disaster recovery strategies, from cheapest to fastest.

| Strategy | RTO and RPO | What runs in the DR Region |
| --- | --- | --- |
| Backup and restore | Hours | Only backups |
| Pilot light | Tens of minutes | Data replicated, core services off |
| Warm standby | Minutes | A scaled-down copy running |
| Multi-site active-active | Near zero | A full copy serving traffic |

[Route 53](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html) routes DNS with health checks. The **failover** policy sends traffic to a secondary when the primary fails, **weighted** splits by percentage, **latency** picks the fastest Region, and **geolocation** picks by the user's location.

**Draw It For Me**

<TODO>

**Key Takeaways**

- At least two AZs survive one failing, and multiple Regions survive a regional outage.
- ALB is layer 7, NLB is layer 4 with static IPs.
- RDS Multi-AZ is for availability, and read replicas are for read scaling.
- Queues and topics decouple components so failures don't cascade.
- DR strategies trade cost for RTO and RPO, from backup and restore to active-active.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| HTTP path or host routing | ALB |
| Static IP, TCP or UDP, millions of requests | NLB |
| Automatic database failover | RDS Multi-AZ, synchronous standby |
| Scale database reads | Read replicas, asynchronous |
| Aurora storage | Six copies across three AZs |
| Multi-Region database | Aurora Global Database, DynamoDB global tables |
| Buffer between producers and consumers | SQS |
| One message to many consumers | SNS fan-out, often to SQS queues |
| Strict order, no duplicates | SQS FIFO |
| SQS visibility timeout | 30s by default |
| SQS retention | 4 days by default, up to 14 |
| Messages that keep failing | Dead-letter queue |
| Cheapest DR | Backup and restore |
| Lowest RTO | Multi-site active-active |
| DNS failover | Route 53 failover policy with health checks |
| S3 copy to another Region | Cross-Region Replication, needs versioning |

**My Doubts**

<TODO>

(saa-performance)=
## Design High-Performing Architectures (24%)

> *Pick the Service That Matches the Access Pattern, Then Cache in Front of It*

A high-performing architecture uses the compute, storage, database, and network option that matches how the workload accesses data, then adds caching where reads repeat. Most questions describe an access pattern, such as millions of small reads or a shared file system, and the answer is the service built for it.

For compute, **EC2** instance families target workloads, such as C for compute, R for memory, I for storage I/O, and P or G for GPUs. **Lambda** runs functions up to 15 minutes, and **ECS**, **EKS**, and **Fargate** run containers, with Fargate removing the servers. **Placement groups** put instances close together (cluster) or apart (spread, partition).

For storage, **EBS** is block storage for one instance in one AZ, with gp3 for general use, io2 for high IOPS, and st1 and sc1 HDDs for throughput and cold data. **EFS** is a shared NFS file system across AZs for Linux, **FSx** provides Windows File Server and Lustre for HPC, and **S3** is object storage, with multipart upload for large files and Transfer Acceleration for distant clients.

For databases, **RDS** and **Aurora** are relational, **DynamoDB** is key-value with single-digit millisecond latency, **Redshift** is the data warehouse, **OpenSearch** searches, and **Neptune** handles graphs. **ElastiCache** (Redis or Memcached) caches any database, and **DAX** caches DynamoDB in microseconds.

At the edge, **CloudFront** caches HTTP content near users, and **Global Accelerator** gives static anycast IPs that route TCP and UDP over the AWS network. **Kinesis Data Streams** ingests real-time streams, and **Data Firehose** delivers them to S3, Redshift, or OpenSearch.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Instance families match workloads, and Lambda runs short functions up to 15 minutes.
- EBS is one instance in one AZ, EFS is shared across AZs, and S3 is object storage.
- DynamoDB is key-value at single-digit milliseconds, and Redshift is the warehouse.
- ElastiCache and DAX cache reads, and CloudFront caches at the edge.
- Global Accelerator speeds up TCP and UDP without caching.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Lambda maximum run time | 15 minutes |
| Containers without managing servers | Fargate |
| Lowest latency between instances | Cluster placement group |
| Highest IOPS block storage | EBS io2 |
| Throughput HDD | EBS st1 |
| Shared file system for Linux across AZs | EFS |
| Windows file shares | FSx for Windows File Server |
| HPC file system | FSx for Lustre |
| Temporary, fastest local disk | Instance store, lost on stop |
| Large S3 uploads | Multipart upload, required above 5 GB |
| Distant S3 uploads | S3 Transfer Acceleration |
| Key-value at any scale | DynamoDB |
| Microsecond DynamoDB reads | DAX |
| Cache for RDS | ElastiCache |
| Analytics warehouse | Redshift |
| Static content near users | CloudFront |
| Static IPs, non-HTTP, global | Global Accelerator |
| Real-time stream ingestion | Kinesis Data Streams |
| Load streams into S3 or Redshift | Data Firehose |

**My Doubts**

<TODO>

(saa-cost)=
## Design Cost-Optimized Architectures (20%)

> *Commit to the Steady Load, Use Spot for the Flexible One, and Tier the Data*

A cost-optimized architecture pays only for what the workload needs, at the cheapest pricing model that fits how it runs. The answer usually combines the right EC2 purchase option, the right S3 storage class, and avoiding data transfer that isn't needed.

**On-Demand** has no commitment. **Reserved Instances** and **Savings Plans** cut the price for a one- or three-year commitment, with Compute Savings Plans applying across instance families, Regions, Fargate, and Lambda. **Spot Instances** use spare capacity at up to 90% off but can be reclaimed with a two-minute notice, so they fit fault-tolerant work. **Dedicated Hosts** serve per-socket licensing.

[S3 storage classes](https://aws.amazon.com/s3/storage-classes/) trade access cost for storage cost, and lifecycle rules move objects between them by age.

| Storage class | When to use it |
| --- | --- |
| Standard | Frequent access |
| Intelligent-Tiering | Unknown or changing access, moves objects automatically |
| Standard-IA<br>One Zone-IA | Infrequent access, multi-AZ or one AZ |
| Glacier Instant Retrieval | Archive read in milliseconds, about once a quarter |
| Glacier Flexible Retrieval | Archive read in minutes to hours |
| Glacier Deep Archive | Cheapest, read within 12 hours |

Data coming into AWS is free, and data going out to the internet, across Regions, and across AZs is charged. A NAT gateway also charges per GB processed, so S3 and DynamoDB traffic from private subnets is cheaper through gateway endpoints. **Cost Explorer**, **Budgets**, **Compute Optimizer**, and **Trusted Advisor** find waste, and cost allocation tags split the bill by team.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Steady load goes on Savings Plans or Reserved Instances, and interruptible load on Spot.
- S3 classes trade access cost for storage cost, and lifecycle rules move data between them.
- Inbound data is free, and outbound, cross-Region, and cross-AZ transfer is charged.
- Gateway endpoints avoid NAT gateway processing charges for S3 and DynamoDB.
- Cost Explorer, Budgets, and Compute Optimizer show where money goes.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Steady 24/7 workload | Savings Plans or Reserved Instances |
| Commitment flexible across services | Compute Savings Plans, also Fargate and Lambda |
| Fault-tolerant batch jobs | Spot Instances, up to 90% off |
| Spot interruption notice | Two minutes |
| Bring your own per-socket license | Dedicated Hosts |
| Unknown access pattern in S3 | Intelligent-Tiering |
| Infrequent, can be recreated | One Zone-IA |
| Archive retrieved in milliseconds | Glacier Instant Retrieval |
| Cheapest archive | Glacier Deep Archive, up to 12 hours to retrieve |
| Move objects by age | S3 lifecycle rules |
| Free data transfer | Inbound from the internet |
| Cheaper S3 access from private subnets | Gateway endpoint instead of NAT gateway |
| Spiky or idle workloads | Serverless, Lambda and DynamoDB on-demand |
| Alert on spend | AWS Budgets |
| Right-size instances | Compute Optimizer |

**My Doubts**

<TODO>

## References

- [AWS Certified Solutions Architect Associate (AWS)](https://aws.amazon.com/certification/certified-solutions-architect-associate/)
- [AWS Solutions Architect Associate Certification (KodeKloud)](https://notes.kodekloud.com/docs/AWS-Solutions-Architect-Associate-Certification/index)
- [Solutions Architecture Exam Guide, What to Focus On (KodeKloud)](https://notes.kodekloud.com/docs/AWS-Solutions-Architect-Associate-Certification/Introduction/Solutions-Architecture-Exam-guide-What-to-focus-on/page)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Shared Responsibility Model (AWS)](https://aws.amazon.com/compliance/shared-responsibility-model/)
- [Policy Evaluation Logic (AWS IAM)](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [Service Control Policies (AWS Organizations)](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)
- [Compare Security Groups and Network ACLs (Amazon VPC)](https://docs.aws.amazon.com/vpc/latest/userguide/infrastructure-security.html)
- [Multi-AZ Deployments (Amazon RDS)](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.html)
- [Disaster Recovery Options in the Cloud (AWS Whitepaper)](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)
- [Choosing a Routing Policy (Amazon Route 53)](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html)
- [Amazon EBS Volume Types (Amazon EBS)](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html)
- [Amazon S3 Storage Classes (AWS)](https://aws.amazon.com/s3/storage-classes/)
- [Amazon EC2 Pricing (AWS)](https://aws.amazon.com/ec2/pricing/)

---

> *I'm Carlos Neto, and this blog is where I share my experiences and open source contributions. More about me on [my home page](/index.md). If you have questions or a different approach, contact me on [LinkedIn](https://www.linkedin.com/in/c-neto/).*

---

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "SAA Revision: The AWS Certified Solutions Architect Associate Exam, Domain by Domain",
      "description": "My revision notes for the AWS Certified Solutions Architect Associate (SAA-C03) exam, one section per domain, from IAM and VPC security to Multi-AZ, caching, and storage classes, with exam cues for each domain.",
      "datePublished": "2027-01-02",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2027/2027-01-02-aws-saa-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2027/2027-01-02-aws-saa-revision/",
      "keywords": ["AWS", "SAA-C03", "AWS Certified Solutions Architect Associate", "Cloud Architecture", "Certification"],
      "author": {"@id": "https://carlosneto.dev/#person"}
    },
    {
      "@type": "Person",
      "@id": "https://carlosneto.dev/#person",
      "name": "Carlos Neto",
      "url": "https://carlosneto.dev/",
      "sameAs": ["https://www.linkedin.com/in/c-neto/", "https://github.com/c-neto"]
    },
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://carlosneto.dev/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": "https://carlosneto.dev/blog/"},
        {"@type": "ListItem", "position": 3, "name": "SAA Revision: The AWS Certified Solutions Architect Associate Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
