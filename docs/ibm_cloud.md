# IBM

1. [IBM Cloud](#ibm-cloud)
2. [IBM cloud Enterprise Sandbox](#ibm-cloud-enterprise-sandbox)
3. [IBM API Connect](#ibm-api-connect)
4. [WebSphere Liberty with support of Java Microservices and Cloud Native Apps](#websphere-liberty-with-support-of-java-microservices-and-cloud-native-apps)
    1. [Open Liberty](#open-liberty)
5. [Red Hat OpenShift on IBM Z and LinuxONE](#red-hat-openshift-on-ibm-z-and-linuxone)
    1. [IBM Storage for Red Hat OpenShift. IBM Spectrum Storage Suite](#ibm-storage-for-red-hat-openshift-ibm-spectrum-storage-suite)
6. [IBM Cloud Paks and OpenShift](#ibm-cloud-paks-and-openshift)
    1. [CloudPaks For Applications (CP4A)](#cloudpaks-for-applications-cp4a)
    2. [IBM Cloud Pak for Multicloud Management (CP4MCM)](#ibm-cloud-pak-for-multicloud-management-cp4mcm)
7. [Videos](#videos)

<center markdown="1">

[![ibm cloud videos](images/ibm_cloud_logo.jpg)](https://www.youtube.com/c/IBMTechnology)

</center>

## IBM Cloud

Scaling a regulated enterprise IBM Cloud estate requires a clear boundary between **foundational enterprise governance** and **shared platform enablement**. While the [IBM Cloud Framework for Financial Services](https://cloud.ibm.com/docs/framework-financial-services?topic=framework-financial-services-about) and [IBM Cloud Deployable Reference Architectures](https://cloud.ibm.com/docs/deployable-reference-architectures?topic=deployable-reference-architectures-vsi-ra) codify zero-trust compliance controls, explicitly separating the **Core** layer from the **Platform** layer prevents ownership ambiguity across Schematics workspaces, IBM Cloud Projects, and operational teams. Isolating low-churn, compliance-critical IaC state in the Core layer from faster-moving shared services in the Platform layer minimizes blast radius and keeps developer enablement from bottlenecking on enterprise-wide governance approvals.

**Core Landing Zone (Foundation and Guardrails)** — Establishes the enterprise-wide control plane, regulated compliance posture, and network perimeter under which every IBM Cloud account operates:

- **Identity and Enterprise Hierarchy**: [IBM Cloud IAM, Account, and Enterprise Management](https://cloud.ibm.com/docs/account) (Access Groups, Trusted Profiles, Enterprise Account Groups, and Resource Groups).
- **Policy and Regulated Compliance**: [IBM Cloud Framework for Financial Services](https://cloud.ibm.com/docs/framework-financial-services?topic=framework-financial-services-about), [IBM Cloud Secure Enterprise and Projects](https://cloud.ibm.com/docs/secure-enterprise), and [Secure Infrastructure for VPC](https://cloud.ibm.com/docs/secure-infrastructure-vpc) (Context-Based Restrictions and compliance baselines).
- **Encryption and Key Management**: Customer-managed hardware encryption with [IBM Key Protect](https://cloud.ibm.com/docs/key-protect?topic=key-protect-about) and Hyper Protect Crypto Services.
- **Core Connectivity**: Hub-and-spoke [IBM Cloud VPC](https://cloud.ibm.com/docs/vpc?topic=vpc-about-networking-for-vpc), [IBM Cloud Transit Gateway](https://cloud.ibm.com/docs/transit-gateway?topic=transit-gateway-about), and [IBM Cloud Direct Link](https://cloud.ibm.com/docs/dl).

**Platform Landing Zone (Shared Capabilities and Enablement)** — Delivers reusable, centralized technical services and developer tooling consumed by product teams:

- **Shared Runtime and Container Platforms**: [Red Hat OpenShift on IBM Cloud (ROKS)](https://cloud.ibm.com/docs/openshift?topic=openshift-getting-started), [IBM Cloud Code Engine](https://cloud.ibm.com/docs/codeengine?topic=codeengine-getting-started), and [IBM Cloud Container Registry](https://cloud.ibm.com/docs/Registry?topic=Registry-getting-started).
- **Shared Operational Services**: Centralized observability with [IBM Cloud Monitoring](https://cloud.ibm.com/docs/monitoring?topic=monitoring-getting-started) and [IBM Cloud Logs](https://cloud.ibm.com/docs/cloud-logs?topic=cloud-logs-getting-started), [IBM Cloud DNS Services](https://cloud.ibm.com/docs/dns-svcs), and [IBM Cloud Secrets Manager](https://cloud.ibm.com/docs/secrets-manager).
- **Data and AI Foundations**: Shared enterprise AI and governance platforms powered by [IBM watsonx.ai](https://www.ibm.com/products/watsonx-ai), watsonx.data, and watsonx.governance.
- **Developer Enablement**: Terraform automation via [IBM Cloud Schematics](https://cloud.ibm.com/docs/schematics) and pre-validated [Deployable Architectures](https://cloud.ibm.com/docs/deployable-reference-architectures?topic=deployable-reference-architectures-vsi-ra).

**Workload Landing Zones (Business Application Delivery)** — Dedicated accounts and VPCs isolated per regulated business domain (such as core banking/ERP, customer-facing platforms, or enterprise AI workloads). Because Context-Based Restrictions, key management, and Transit Gateway routing are inherited from the Core and Platform layers, product teams can ship compliant software rapidly without re-implementing foundational infrastructure.

Ultimately, an IBM Cloud landing zone is not merely a VPC topology—it is the executable blueprint of an enterprise cloud operating model.

| Dimension | Core Landing Zone | Platform Landing Zone | Workload Landing Zones |
| :--- | :--- | :--- | :--- |
| **Primary Mandate** | Govern and constrain | Enable and standardize | Deliver business value |
| **Core Scope** | IAM, hub VPC/Transit Gateway, compliance controls, KMS, billing | Shared ROKS/Code Engine, watsonx, observability, Schematics | Regulated business applications, APIs, and domain data |
| **Ownership** | Cloud Architecture and Security Governance | Platform Engineering and Enablement | Application and Product Teams |
| **Change Cadence** | Low-frequency, tightly controlled | Moderate-frequency, iterative service updates | High-frequency, continuous deployment |
| **Consumers** | Platform services and all enterprise accounts | Workload landing zones and engineering teams | End users and business stakeholders |

<center markdown="1">

[![Enterprise IBM Cloud Landing Zone Architecture by Nubenetes comparing Core Landing Zone, Platform Landing Zone, and Workload Landing Zones](images/nubenetes_ibm_cloud_landing_zones_core_vs_platform.jpg)](https://cloud.ibm.com/docs/deployable-reference-architectures?topic=deployable-reference-architectures-vsi-ra)

</center>

- [IBM Cloud](https://www.ibm.com/solutions/cloud)
- [Red Hat OpenShift on IBM Cloud](https://www.ibm.com/solutions/cloud/openshift)
- [IBM Knowledge Center 🌟](https://www.ibm.com/docs/en)
- [IBM Leverages Containers to Advance DevOps on Mainframes](https://cloudnativenow.com/topics/cloudnativedevelopment/ibm-leverages-containers-to-advance-devops-on-mainframes)
- [xataka.com: IBM se multiplica: la IBM de siempre mantiene el foco en la nube, pero crea una nueva empresa para los servicios de red gestionados 🌟](https://www.xataka.com/pro/ibm-se-parte-dos-109-anos-despues-nube-da-dinero-que-se-creara-empresa-centrada-ella)
- [reuters.com: IBM to break up 109-year old company to focus on cloud growth 🌟](https://www.reuters.com/article/us-ibm-divestiture/ibm-to-break-up-109-year-old-company-to-focus-on-cloud-growth-idUSKBN26T1TZ)

## IBM cloud Enterprise Sandbox

## IBM API Connect

- [IBM API Connect](https://www.ibm.com/docs/en/api-connect)

## WebSphere Liberty with support of Java Microservices and Cloud Native Apps

- [WebSphere Liberty](https://developer.ibm.com/wasdev) A fast, light, awesome runtime for your Java apps and microservices, free for developers, and built on Open Liberty.
- [Download WAS Liberty](https://openliberty.io/downloads/)
- [DockerHub: websphere-liberty](https://hub.docker.com/_/websphere-liberty) Official IBM WebSphere Application Server for Developers Liberty image.

### Open Liberty

- [openliberty.io](https://openliberty.io) A lightweight open framework for building fast and efficient cloud-native Java microservices. Build cloud-native apps and microservices while running only what you need. 
- [github.com/openliberty](https://github.com/openliberty)
- [developers.redhat.com: Support for GraphQL with Open Liberty 20.0.0.6](https://developers.redhat.com/blog/2020/06/17/support-for-graphql-with-open-liberty-20-0-0-6)

## Red Hat OpenShift on IBM Z and LinuxONE

- [IBM and Red Hat bring OpenShift to IBM Z and LinuxONE](https://www.redhat.com/en/blog/ibm-and-red-hat-bring-openshift-to-ibm-z-and-linuxone)
- [Red Hat OpenShift Installation Process Experiences on IBM Z/LinuxONE](https://www.redhat.com/en/blog/red-hat-openshift-installation-process-experiences-on-ibm-z-linuxone) This article only covers the installation process, for day 2 operations, keep in mind that no storage was configured for workloads that requires persistent storage.
- [Installing OCP in a Mainframe z-series](https://www.redhat.com/en/blog/installing-ocp-in-a-mainframe-z-series)
- [OpenShift Container Platform 4.2. Installing on IBM Z (html)](https://access.redhat.com/documentation/en-us/openshift_container_platform/4.2/html/installing_on_ibm_z)
- [OpenShift Container Platform 4.2. Installing on IBM Z (pdf)](https://access.redhat.com/documentation/en-us/openshift_container_platform/4.2/pdf/installing_on_ibm_z)

### IBM Storage for Red Hat OpenShift. IBM Spectrum Storage Suite

- [IBM Spectrum](https://www.ibm.com/solutions) IBM Spectrum Storage software for data-driven architecture. A complete storage software family with AI-infused capability that changes the economics of storage on-prem and in the hybrid multicloud.
- [redbooks.ibm.com: IBM Storage for Red Hat OpenShift. IBM block storage & IBM Spectrum Scale](https://www.redbooks.ibm.com/abstracts/redp5565.html)

## IBM Cloud Paks and OpenShift
  - [IBM Vault 2.0 UI Enhancements and Reporting Improvements](https://t.co/cvOceuueCF) - This update to IBM Vault 2.0 focuses on improving the user interface for better feature discoverability and product usability. It also includes reporting enhancements to provide greater transparency and support for forecasting.

- [IBM Cloud Pak Playbook: cloudpak8s.io](https://cloudpak8s.io)
- **What are IBM Cloud Paks?** Beyond containers and Kubernetes, enterprises need to orchestrate their production topology, and to provide management, security and governance for their applications. They need to do this while improving efficiency and resiliency, reducing costs and maximizing ROI.
- IBM Cloud® Paks are enterprise-ready, containerized software solutions that give clients an open, faster and more secure way to move core business applications to any cloud. Each IBM Cloud Pak® includes containerized IBM middleware and common software services for development and management, on top of a common integration layer — designed to **reduce development time by up to 84 percent and operational expenses by up to 75 percent**. **IBM Cloud Paks run wherever Red Hat® OpenShift® runs** and are optimized for productivity and performance on [Red Hat OpenShift on IBM Cloud](https://www.ibm.com/solutions/cloud/openshift).

### CloudPaks For Applications (CP4A)

- [IBM Cloud Pak For Applications Overview](https://cloudpak8s.io/apps/cp4a_overview) The **Cloud Pak for Applications** provides product offerings to support **modernizing existing applications and building new cloud native applications**. The applications run within a **Kubernetes cluster** provided with the **Red Hat OpenShift Container Platform**. The focus provided here is on running application workloads as containers. The Cloud Pak for Applications is a bundle of multiple offerings.  This diagram provides an overview of what offerings are included and what they would be used for:

<center markdown="1">

[![cp4a_overview](images/cloudpak8s-overview.png)](https://cloudpak8s.io/apps/cp4a_overview)

</center>

### IBM Cloud Pak for Multicloud Management (CP4MCM)

- Alternative to [Red Hat Advanced Cluster Management for Kubernetes](https://www.redhat.com/en/technologies/management/advanced-cluster-management)
- [IBM Cloud Pak for Multicloud Management](https://www.ibm.com/solutions/cloud/cloud-pak-for-management) Automated, end-to-end lifecycle management for applications and IT operations.
- [IBM Knowledge Center: IBM Cloud Pak for Multicloud Management](https://www.ibm.com/docs/en/cloud-paks/cp-management) The IBM Cloud Pak for Multicloud Management, running on Red Hat® OpenShift®, provides consistent visibility, governance, and automation from on premises to the edge.
- [medium.com/search?q=cp4mcm](https://medium.com/search?q=cp4mcm)
- [medium: tagged/cp4mcm](https://medium.com/ibm-cloud-paks-help-and-guidance-from-ibm-cloud/tagged/cp4mcm)
    - [medium: IBM Multicloud Manager Cluster Sizing](https://medium.com/@cdoan/ibm-multicloud-manager-cluster-sizing-bc3b609b7de9)
    - [medium: Installing Monitoring Module on IBM Cloud Pak for MultiCloud Management](https://medium.com/ibm-cloud-paks-help-and-guidance-from-ibm-cloud/installing-monitoring-module-on-ibm-cloud-pak-for-multicloud-management-v1-3-0-58e5d3e5e047)
- [github.com/IBM/CP4MCM-SDK : Business Partner App Integration with IBM MCM](https://github.com/IBM/CP4MCM-SDK) Repo to hold and manage documentation and samples for the CloudPak for MCM components. Integrating business partner apps into IBM Cloud Pak for Multicloud Management (MCM) can be mutually beneficial to both parties. Depending on the business partner’s app, there may be different scenarios and requirements for the integration. This repository provides documentations and samples for various scenarios to help business partners integrate their app into IBM MCM.

## Videos

??? note "Click to expand!"

	<center markdown="1">

	<iframe width="560" height="315" src="https://www.youtube.com/embed/78wvDIK5Hys" frameborder="0" allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>

	</center>