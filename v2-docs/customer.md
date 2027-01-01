---
type: curation-hub
okf_version: "0.3"
name: "Customer Success Stories. Cloud Native Projects"
dimension: "Architectural Foundations"
resource_count: 35
fresh_2025_2026_count: 7
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/customer.md"
description: "Top Customer resources for 2026, AI-ranked: chaimeleon.eu, BMW InnovationLab and more — curated Cloud Native tools, guides and references."
---
# Customer Success Stories. Cloud Native Projects

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Architectural%20Foundations" title="Explore all Architectural Foundations categories">Architectural Foundations</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>35</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>7</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 35 Links ↓</a><a class="v2-intel-v1" href="/v1/customer/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2024</span></div>
  <div class="v2-pick-card__title"><a href="https://health.google/imaging-and-diagnostics" target="_blank" rel="noopener noreferrer">health.google: AI-enabled imaging and diagnostics previously thought impossible</a></div>
  <p class="v2-pick-card__desc">Outlines Google Health&#x27;s technical breakthroughs in AI-enabled diagnostic imaging, emphasizing deep learning models for diabetic retinopathy, lung...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://www.infoworld.com/article/2335723/why-mercedes-benz-runs-on-900-kubernetes-clusters.html" target="_blank" rel="noopener noreferrer">infoworld.com: Why Mercedes-Benz runs on 900 Kubernetes clusters</a></div>
  <p class="v2-pick-card__desc">Details the architectural rationale behind Mercedes-Benz&#x27;s deployment of over 900 highly-segregated Kubernetes clusters globally. To balance...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://quarkus.io/blog/decathlon-user-story" target="_blank" rel="noopener noreferrer">quarkus.io: VCStream: a new messaging platform for DECATHLON’s Value Chain, built on Quarkus</a></div>
  <p class="v2-pick-card__desc">Outlines Decathlon&#x27;s development of VCStream, a high-throughput messaging platform built on Quarkus to optimize its global supply and value chain....</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://thenewstack.io/how-deutsche-telekom-manages-edge-infrastructure-with-gitops" target="_blank" rel="noopener noreferrer">thenewstack.io: How Deutsche Telekom Manages Edge Infrastructure with GitOps</a></div>
  <p class="v2-pick-card__desc">Explores how Deutsche Telekom automates and manages thousands of highly-distributed edge infrastructure deployments using GitOps paradigms. By...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://www.youtube.com/watch?v=UmbjwSK9b3I" target="_blank" rel="noopener noreferrer">youtube: Keynote: 7 Years of Running Kubernetes for Mercedes-Benz - Jens Erat, Peter Mueller, Sabine Wolz</a></div>
  <p class="v2-pick-card__desc">A technical retrospective spanning seven years of operating Kubernetes clusters at Mercedes-Benz. The speakers share crucial architectural...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2022</span></div>
  <div class="v2-pick-card__title"><a href="https://aws.amazon.com/blogs/industries/astrazenecas-drug-design-program-built-using-aws-wins-innovation-award" target="_blank" rel="noopener noreferrer">aws.amazon.com: AstraZeneca’s Drug Design Program Built using AWS wins Innovation Award</a></div>
  <p class="v2-pick-card__desc">Analyzes AstraZeneca&#x27;s cloud-native molecular drug design framework, which earned an AWS Innovation Award. The architecture leverages AWS...</p>
</article>
</div>

<div id="curated-resources" class="v2-resources-start"></div>

## Infrastructure Orchestration

### Container Platforms

#### Kubernetes At Scale

  - **(2023)** [==infoworld.com: Why Mercedes-Benz runs on 900 Kubernetes clusters==](https://www.infoworld.com/article/2335723/why-mercedes-benz-runs-on-900-kubernetes-clusters.html) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Details the architectural rationale behind Mercedes-Benz's deployment of over 900 highly-segregated Kubernetes clusters globally. To balance multi-tenancy risk, blast radius mitigation, and compliance across geographical boundaries, the engineering team opted for a fleet management model using declarative GitOps pipelines. This scale illustrates the operational viability of running numerous, small, purpose-built clusters instead of giant, complex, shared multi-tenant systems.
  - **(2023)** [==youtube: Keynote: 7 Years of Running Kubernetes for Mercedes-Benz - Jens Erat, Peter Mueller, Sabine Wolz==](https://www.youtube.com/watch?v=UmbjwSK9b3I) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/UmbjwSK9b3I' data-yt-raw='https://www.youtube.com/watch?v=UmbjwSK9b3I' data-yt-short='0' data-yt-title='youtube: Keynote: 7 Years of Running Kubernetes for Mercedes-Benz - Jens Erat, Peter Mueller, Sabine Wolz'>▶ Watch</button> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A technical retrospective spanning seven years of operating Kubernetes clusters at Mercedes-Benz. The speakers share crucial architectural insights regarding cluster lifecycle automation, centralized telemetry, platform engineering organizational structures, and the evolution of their self-service developer platforms. It acts as an authoritative operational guide for deploying Kubernetes at enterprise scale.
### Cloud Security

  - **(2022)** [==falco.org/about/case-studies/incepto-medical: Protect shared clusters for medical imaging==](https://falco.org/about/case-studies/incepto-medical) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[CASE STUDY]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> <span class='md-tag v2-tag-hidden' hidden>[GPU]</span> — Shows how Incepto Medical leverages Falco to secure multi-tenant Kubernetes clusters processing highly-sensitive patient medical imaging. Falco detects anomalous runtime container activity, raw system calls, and unauthorized namespace access in real-time. This runtime instrumentation enables compliance with stringent medical data privacy regulations (e.g., GDPR, HIPAA) without introducing heavy performance overhead to GPU-intensive AI inference workloads.
### Edge Computing

  - **(2023)** [==thenewstack.io: How Deutsche Telekom Manages Edge Infrastructure with GitOps==](https://thenewstack.io/how-deutsche-telekom-manages-edge-infrastructure-with-gitops) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Explores how Deutsche Telekom automates and manages thousands of highly-distributed edge infrastructure deployments using GitOps paradigms. By defining edge environments declaratively in Git and leveraging tools like Argo CD and Flux, they ensure consistency and zero-touch provisioning across heterogeneous telecom nodes. This architecture significantly minimizes manual field configurations and limits configuration drift.
### Open Source Software

  - **(2024)** [github.com/mercedes-benz](https://github.com/mercedes-benz) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official GitHub portal for Mercedes-Benz's open-source initiatives. It hosts various developer tools, utility libraries, and SDKs dedicated to automotive software, showing their commitment to transparent, community-driven development in modern vehicles. It serves as an archive and collaboration hub for internal components exposed to the open-source ecosystem.
## Data Management

### Healthcare Tech

#### AI Diagnostics

  - **(2024)** [==health.google: AI-enabled imaging and diagnostics previously thought impossible==](https://health.google/imaging-and-diagnostics) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Outlines Google Health's technical breakthroughs in AI-enabled diagnostic imaging, emphasizing deep learning models for diabetic retinopathy, lung screening, and oncology detection. Google’s infrastructure leverages specialized TPUs (Tensor Processing Units) to execute low-latency inferences directly at the point of care. It illustrates the clinical value of integrating automated computer-vision assistance directly into traditional clinical workstations.
  - **(2023)** [**hms.harvard.edu: Does AI Help or Hurt Human Radiologists’ Performance? It Depends on the Doctor**](https://hms.harvard.edu/news/does-ai-help-or-hurt-human-radiologists-performance-depends-doctor) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Investigates the human-AI interface within radiology, detailing how AI assistance does not universally improve diagnostics but depends on the doctor's specific expertise and the system's operational design. This research underscores that AI tools should not be deployed as absolute diagnostic arbiters but as contextual assistants, highlighting the need for UI/UX integration that exposes model confidence and reasoning paths.
  - **(2024)** [cronicaglobal.elespanol.com: Roberto Ardon (Incepto): "A la IA no se le pueden pedir imposibles"](https://cronicaglobal.elespanol.com/vida/20240604/roberto-ardon-incepto-ia-pueden-pedir-imposibles/860164103_0.html) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — An interview with Roberto Ardon, co-founder of Incepto Medical, framing the realistic capabilities and limitations of clinical AI deployment in European hospitals. Ardon discusses how AI should be engineered as a targeted productivity tool (e.g., reducing routine screening fatigue) rather than a replacement for human clinicians. It offers deep insights into market deployment, medical device certification, and data security hurdles.
  - **(2023)** [imperialbiosciencereview.wordpress.com: Redefining diagnostics: the integration of machine learning in medical imaging](https://imperialbiosciencereview.wordpress.com/2023/05/26/redefining-diagnostics-the-integration-of-machine-learning-in-medical-imaging-2) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive review of the algorithmic and pipeline mechanics behind machine learning integration in clinical imaging diagnostics. It covers key bottlenecks including image normalization, bounding-box annotations, model interpretability, and the challenge of adversarial attacks in clinical datasets. It serves as a great structural introduction to medical imaging ML architectures.
### Bioinformatics

#### Medical Imaging Platforms

  - **(2024)** [**chaimeleon.eu**](https://chaimeleon.eu) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — CHAIMELEON is an EU-funded initiative aiming to establish a structured, secure repository of cancer bioimages to train AI algorithms. The system employs strict data anonymization, standardized DICOM processing pipelines, and federated cloud-edge storage networks to facilitate collaborative oncological research. It sets a benchmark for privacy-preserving, multi-national healthcare data sharing infrastructures.
  - **(2023)** [**biobanking.com: Europe’s Leading Cancer Image Biobank (EUCAIM) Launched by Quibim and European Commission**](https://www.biobanking.com/europes-leading-cancer-image-biobank-eucaim-launched-by-quibim-and-european-commission) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Highlights the official launch of the European Cancer Image Infrastructure (EUCAIM), spearheaded by Quibim and the European Commission. Designed to store and host over tens of millions of cancer images, the platform employs a federated, decentralized architecture to safeguard patient privacy while enabling AI training models. This marks a massive leap forward in clinical multi-modal data consolidation across the European Union.
  - **(2023)** [valenciaplaza.com: El IIS La Fe liderará la dirección científica del Nodo Central del Atlas de Imágenes en Cáncer](https://valenciaplaza.com/iis-fe-liderara-direccion-cientifica-nodo-central-atlas-imagenes-cancer) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Discusses the selection of IIS La Fe (Valencia) to lead the scientific coordination of the EUCAIM Central Node (European Cancer Image Infrastructure). The architecture features centralized governance coordinating with federated storage nodes to securely ingest, label, and disseminate oncological datasets. This node represents a milestone in federated, secure European clinical data platforms.
  - **(2023)** [**nature.com: Quibim: empowering biopharma to turn images into actionable predictions using artificial intelligence**](https://www.nature.com/articles/d43747-023-00028-w) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Highlights Quibim's advanced quantitative imaging platform that transforms raw medical images into biomarker-driven predictive insights for biopharma. Utilizing convolutional neural networks and robust data-ingestion systems, Quibim standardizes clinical trial imaging datasets across various vendor formats. This enables biopharma researchers to track drug efficacy with high statistical precision, shortening drug discovery cycles.
## Cloud Platform

### Bioinformatics (1)

  - **(2022)** [==aws.amazon.com: AstraZeneca’s Drug Design Program Built using AWS wins Innovation Award==](https://aws.amazon.com/blogs/industries/astrazenecas-drug-design-program-built-using-aws-wins-innovation-award) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[CASE STUDY]</span> — Analyzes AstraZeneca's cloud-native molecular drug design framework, which earned an AWS Innovation Award. The architecture leverages AWS high-performance computing (HPC) and serverless batch processing to run massive, parallel virtual screenings and machine learning models. This scalable platform drastically reduces the time needed to evaluate candidate compounds, showcasing cloud infrastructure as a force multiplier in pharmaceutical research.
### DevOps and Automation

  - **(2023)** [**redhat.com: The Volkswagen Group builds automated testing environment**](https://www.redhat.com/en/success-stories/the-volkswagen-group) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[CASE STUDY]</span> — Explores Volkswagen Group's migration to an automated software-defined testing environment built on Red Hat OpenShift. This platform-based approach streamlines verification cycles for ECU software, accelerating vehicle-to-cloud development pipelines. By leveraging containerized testing nodes and Kubernetes orchestration, VW drastically reduced testing feedback loops while maintaining safety-critical compliance.
### Enterprise Solutions

  - **(2024)** [**aws.amazon.com/blogs/industries: BMW Group Develops a GenAI Assistant to Accelerate Infrastructure Optimization on AWS**](https://aws.amazon.com/blogs/industries/bmw-group-develops-a-genai-assistant-to-accelerate-infrastructure-optimization-on-aws) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[CASE STUDY]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — This case study highlights BMW Group's deployment of a generative AI assistant on AWS designed to automate and optimize cloud infrastructure operations. By synthesizing telemetry data and AWS resource metrics, the assistant accelerates infrastructure diagnostics, reduces operational overhead, and drives cost-efficient resource provisioning. It demonstrates how LLMs can be integrated into enterprise cloud operations (AIOps) to simplify complex architectural decision-making.
### Healthcare Tech (1)

  - **(2023)** [**aws.amazon.com: Accelerating radiology imaging workflows with relevant clinical context on AWS**](https://aws.amazon.com/blogs/industries/accelerating-radiology-imaging-workflows-with-relevant-clinical-context-on-aws) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Focuses on accelerating radiology imaging workflows using serverless AWS services to contextualize clinical data. The architecture integrates Picture Archiving and Communication Systems (PACS) with Electronic Health Records (EHR) through serverless APIs and machine learning processing, delivering contextualized, real-time insights to radiologists. This reduces latency in diagnostics while maintaining compliance with HIPAA standards.
## System Architecture

### Messaging Systems

  - **(2023)** [==quarkus.io: VCStream: a new messaging platform for DECATHLON’s Value Chain, built on Quarkus==](https://quarkus.io/blog/decathlon-user-story) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[CASE STUDY]</span> — Outlines Decathlon's development of VCStream, a high-throughput messaging platform built on Quarkus to optimize its global supply and value chain. Quarkus's sub-atomic, reactive execution model allowed Decathlon to dramatically reduce memory footprint and startup times compared to traditional Spring Boot setups. The architecture utilizes reactive streams and Kafka integrations to deliver real-time data synchronization at scale.
### Open Source Software (1)

  - **(2023)** [**thenewstack.io: Mercedes-Benz: 4 Reasons to Sponsor Open Source Projects**](https://thenewstack.io/mercedes-benz-4-reasons-to-sponsor-open-source-projects) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Outlines four strategic motivations for Mercedes-Benz to sponsor open-source software. By funding critical up-stream components, the enterprise reduces technical debt, improves system security, attracts elite software engineering talent, and actively influences standard roadmaps. It provides a blueprint for enterprise open-source program offices (OSPOs) seeking to justify upstream contributions.
  - **(2021)** [genbeta.com: El software de los coches de Mercedes contiene código abierto y en vez de distribuirlo en GitHub usan un CD](https://www.genbeta.com/desarrollo/software-coches-mercedes-contiene-codigo-abierto-vez-distribuirlo-github-usan-cd) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span> 🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Discusses a compliance and distribution anomaly where Mercedes-Benz distributed open-source software license obligations to users via physical CDs rather than modern online hosting platforms like GitHub. It highlights the complex legal compliance landscape of embedded software in legacy automotive supply chains and the slow adaptation of hardware-centric legal teams to modern developer operations.
### Data Management (1)

  - **(2024)** [**xataka.com: El Excel se ha usado en la Fórmula 1 hasta que se han dado cuenta que no es la mejor forma de controlar las 20.000 piezas del coche**](https://www.xataka.com/automovil/excel-se-ha-usado-formula-1-que-se-han-dado-cuenta-que-no-mejor-forma-controlar-20-000-piezas-coche) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Investigates Williams Racing's historic reliance on Microsoft Excel for managing over 20,000 individual Formula 1 car components, and their subsequent modernization. The lack of relational integrity, collaborative concurrency, and historical audit trails in spreadsheets led to massive operational overhead and design desynchronization. This serves as a stark warning on the limits of "shadow IT" and the urgent necessity of database-backed configuration management databases (CMDBs).
### Industrial Engineering

  - **(2023)** [hibridosyelectricos.com: Tesla recurre a China para aumentar la calidad de fabricación de sus coches eléctricos](https://www.hibridosyelectricos.com/coches/tesla-recurre-china-calidad-fabricacion-coches-electricos_66230_102.html) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Examines Tesla's adaptation of W. Edwards Deming’s Total Quality Management (TQM) principles at the Shanghai Gigafactory under Tom Zhu. The article contrasts how focusing on systemic quality optimizations organically drives down production costs, refuting the legacy approach of prioritizing cost reduction at the expense of engineering refinement. This demonstrates how modern automated manufacturing lines mimic clean software deployment pipelines using feedback loops.
  - **(2022)** [teslarati.com: IDRA finishes 9,000-ton Giga Press; Tesla expecting it any day now](https://www.teslarati.com/idra-9000-ton-giga-press) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Reports on IDRA's completion of the 9,000-ton Giga Press casting machine destined for Tesla Cybertruck production. From an architectural perspective, gigacasting simplifies the vehicle's structural assembly by consolidating dozens of stamped metal parts into a single monolithic cast. This paradigm parallels software component optimization, substituting highly complex integration pipelines with cohesive, single-piece execution units.
### Automotive Systems

  - **(2023)** [xataka.com: El auge del coche eléctrico y autónomo se ha topado con otra barrera: el software. Volkswagen lo sabe bien](https://www.xataka.com/movilidad/auge-coche-electrico-autonomo-se-ha-topado-otra-barrera-software-volkswagen-sabe-bien) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Analyzes the structural and architectural software challenges faced by Volkswagen (specifically Cariad) during its transition to Electric Vehicles (EVs) and Autonomous Driving (AD). The analysis covers the friction between legacy hardware-centric development cycles and modern, unified software-defined platform architectures. It highlights how decoupled hardware/software layers are critical to avoiding catastrophic launch delays in complex distributed automotive systems.
## Organizational Culture

### Migration Journeys

#### BMW Group

  - **(2026)** [BMW IT-Zentrum](https://www.facebook.com/pages/BMW-IT-Zentrum/122968844423716)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Curator Insight points to the corporate hub for BMW's extensive IT and software innovation efforts. Live Grounding highlights BMW's massive internal platform engineering evolution, using Kubernetes and cloud-native standards to manage connected car telemetry and smart-manufacturing software pipelines globally.
  - **(2021)** [linkedin.com/pulse: How BMW uses Redhat OpenShift?](https://www.linkedin.com/pulse/how-bmw-uses-redhat-openshift-bobby-singh)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Curator Insight outlines the functional details of how BMW Group integrated Red Hat OpenShift to power their connected car ecosystem. Live Grounding verifies that OpenShift clusters serve as the backbones for real-time telemetry processing, enabling secure, low-latency API interactions with vehicles globally.
  - **(2020)** [BMW takes digital innovation into the fast lane with Red Hat Openshift Container Platform](https://www.linkedin.com/pulse/bmw-takes-digital-innovation-fast-lane-red-hat-openshift-mendus)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Curator Insight highlights the strategic cloud-native alignment of BMW with Red Hat OpenShift to run critical manufacturing systems. Live Grounding outlines how hybrid cloud infrastructure allows the enterprise to standardize edge environments at assembly plants while maintaining dynamic cloud scalability.
  - **(2020)** [Red Hat OpenShift Container Platform Takes Digital Innovation into the Fast Lane with Major European Automaker](https://www.redhat.com/es/about/press-releases/red-hat-openshift-container-platform-takes-digital-innovation-fast-lane-major-european-automaker) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Curator Insight documents a major European automaker (BMW Group) adopting Red Hat OpenShift to streamline application delivery. Live Grounding confirms this as a milestone enterprise container deployment, using OpenShift to drive autonomous driving workloads and predictive maintenance across dynamic multi-cloud environments.
  - **(2018)** [Youtube: BMW enables the BMW Group to deliver the continuous service that today's consumers expect (video starts at 1:29:00)](https://www.youtube.com/watch?time_continue=5340&v=FUu4kMc0PL8) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/FUu4kMc0PL8' data-yt-raw='https://www.youtube.com/watch?time_continue=5340&amp;v=FUu4kMc0PL8' data-yt-short='0' data-yt-title='Youtube: BMW enables the BMW Group to deliver the continuous service that today&#x27;s consumers expect (video starts at 1:29:00)'>▶ Watch</button>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Curator Insight shares a keynote detailing how OpenShift and cloud-native design enabled BMW to execute zero-downtime microservice updates. Live Grounding validates this transformation as a key paradigm shift, proving that legacy automotive giants can achieve fast, continuous release cycles safely.
## Cars24

  - **(2026)** [How Cars24 scales conversations and builds faster with OpenAI](https://openai.com/index/cars24) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for How Cars24 scales conversations and builds faster with OpenAI covering Cars24 in Customer (openai.com).
## Deutsche Telekom

  - **(2026)** [How Deutsche Telekom is rewiring telecommunications with AI](https://openai.com/index/deutsche-telekom) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Deutsche Telekom leverages OpenAI models for real-time voice translation, customer service transformation, and network operations.
## Domain Apis

  - **(2026)** [BMW InnovationLab](https://github.com/BMW-InnovationLab) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — The GitHub organization hosting open-source tools, scripts, and algorithms developed by BMW's InnovationLab team. These projects focus on supply chain optimizations, computer vision algorithms, and robotic tooling modules.
## Gilbert Tobin

  - **(2026)** [How law firm Gilbert + Tobin governs and scales AI with OpenAI](https://openai.com/index/gilbert-tobin) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for How law firm Gilbert + Tobin governs and scales AI with OpenAI covering Gilbert  Tobin in Customer (openai.com).
## Omio

  - **(2026)** [How Omio is building the future of conversational travel](https://openai.com/index/omio) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for How Omio is building the future of conversational travel covering Omio in Customer (openai.com).
## Samsung

  - **(2026)** [Samsung Electronics brings ChatGPT and Codex to employees](https://openai.com/index/samsung-electronics-chatgpt-codex-deployment) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Samsung Electronics brings ChatGPT and Codex to employees covering Samsung in Customer (openai.com).

---
💡 **Explore Related:** [Introduction](./introduction.md) | [FAQ](./faq.md) | [Kubernetes](./kubernetes.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [Azure](./azure.md)

