# Machine Learning Ops (MLOps) and Data Science

1. [Introduction. MLOps](#introduction-mlops)
2. [MLOps Roadmap](#mlops-roadmap)
3. [Blogs](#blogs)
4. [ML Infra](#ml-infra)
5. [Object Detection Libraries](#object-detection-libraries)
6. [MLFlow](#mlflow)
7. [Kubeflow](#kubeflow)
8. [Flyte](#flyte)
9. [AWS ML](#aws-ml)
10. [Azure ML](#azure-ml)
11. [Databricks](#databricks)
12. [KServe Cloud Native Model Server](#kserve-cloud-native-model-server)
13. [Data Science](#data-science)
14. [Machine Learning workloads in kubernetes using Nix and NVIDIA. Running NVIDIA GPUs on Kubernetes](#machine-learning-workloads-in-kubernetes-using-nix-and-nvidia-running-nvidia-gpus-on-kubernetes)
15. [Meta LLama](#meta-llama)
16. [Other Tools](#other-tools)
17. [Debugging ML Jobs](#debugging-ml-jobs)
18. [Samples](#samples)
19. [ML Courses](#ml-courses)
20. [ML Competitions and Challenges](#ml-competitions-and-challenges)
21. [Polls](#polls)
22. [Tweets](#tweets)

## Introduction. MLOps

- [cd.foundation: Announcing the CD Foundation MLOps SIG](https://cd.foundation/blog/2020/02/11/announcing-the-cd-foundation-mlops-sig)
- [dafriedman97.github.io: Machine Learning from Scratch](https://dafriedman97.github.io/mlbook/content/introduction.html) Derivations in Concept and Code.
- [cortex.dev: How to build a pipeline to retrain and deploy models](https://www.cortex.dev/post/how-to-build-a-pipeline-to-retrain-and-deploy-models)
- [github: A very Long never ending Learning around Data Engineering & Machine Learning](https://github.com/abhishek-ch/around-dataengineering)
- [towardsdatascience.com: A Kubernetes architecture for machine learning web-application deployments](https://towardsdatascience.com/a-kubernetes-architecture-for-machine-learning-web-application-deployments-632f7765ef29) Use Kubernetes to reduce machine learning infrastructure costs and scale resources with ease.
- [cloud.google.com: How to use a machine learning model from a Google Sheet using BigQuery ML](https://cloud.google.com/blog/topics/developers-practitioners/how-use-machine-learning-model-google-sheet-using-bigquery-ml)
- [itnext.io: Building ML Componentes on Kubernetes](https://itnext.io/building-ml-componentes-on-kubernetes-fc7e24cb9269?gi=d3b90ca0a89f)
- [towardsdatascience.com: Deploying An ML Model With FastAPI — A Succinct Guide](https://towardsdatascience.com/deploying-an-ml-model-with-fastapi-a-succinct-guide-69eceda27b21)
- [cloudblogs.microsoft.com: Simple steps to create scalable processes to deploy ML models as microservices](https://opensource.microsoft.com/blog/2021/07/09/simple-steps-to-create-scalable-processes-to-deploy-ml-models-as-microservices)
- [ML Platform Workshop](https://github.com/aporia-ai/mlplatform-workshop) Example code for a basic ML Platform based on Pulumi, FastAPI, DVC, MLFlow and more
- [rubrix](https://github.com/argilla-io/argilla) A free and open-source tool to explore, label, and monitor data for NLP projects.
- [towardsdatascience.com: Automatically Generate Machine Learning Code with Just a Few Clicks](https://towardsdatascience.com/automatically-generate-machine-learning-code-with-just-a-few-clicks-7901b2334f97) Using Traingenerator to easily create PyTorch and scikit-learn template codes for machine learning model training
- [towardsdatascience.com: Schemafull streaming data processing in ML pipelines](https://towardsdatascience.com/using-kafka-with-avro-in-python-da85b3e0f966) Making containerized Python streaming data pipelines leverage schemas for data validation using Kafka with AVRO and Schema Registry
- [analyticsindiamag.com: Top tools for enabling CI/CD in ML pipelines](https://analyticsindiamag.com/ai-trends/top-tools-for-enabling-ci-cd-in-ml-pipelines)
- [towardsdatascience.com: Step-by-step Approach to Build Your Machine Learning API Using Fast API](https://towardsdatascience.com/step-by-step-approach-to-build-your-machine-learning-api-using-fast-api-21bd32f2bbdb) A fast and simple approach to serve your model as an API
- [ravirajag.dev: MLOps Basics - Week 10: Summary](https://www.ravirajag.dev/blog/mlops-summary)
- [==mikeroyal/Kubernetes-Guide: Machine Learning== 🌟](https://github.com/mikeroyal/Kubernetes-Guide/blob/main/README.md)
- [medium.com/workday-engineering: Implementing a Fully Automated Sharding Strategy on Kubernetes for Multi-tenanted Machine Learning Applications](https://medium.com/workday-engineering/implementing-a-fully-automated-sharding-strategy-on-kubernetes-for-multi-tenanted-machine-learning-4371c48122ae)
- [==medium.com/globant: Advantages of Deploying Machine Learning models with Kubernetes== 🌟](https://medium.com/globant/advantages-of-deploying-machine-learning-models-with-kubernetes-8454cc7c565e)
- [medium.com/pythoneers: MLOps: Tool Stack Requirement in Machine Learning Pipeline](https://medium.com/pythoneers/mlops-tool-stack-requirement-in-machine-learning-pipeline-474b39f09dfc) Tools and technologies in machine learning lifecycle
- [medium.com/formaloo: How no-code platforms are democratizing data science and software development 🌟](https://medium.com/formaloo/making-databases-as-easy-as-playing-with-legos-no-code-no-problem-ed41d4fde269)
- [towardsdatascience.com: From Jupyter Notebooks to Real-life: MLOps 🌟](https://towardsdatascience.com/from-jupyter-notebooks-to-real-life-mlops-9f590a7b5faa) Why is it a must-have?
- [datarevenue.com: Airflow vs. Luigi vs. Argo vs. MLFlow vs. KubeFlow](https://www.datarevenue.com/en-blog/airflow-vs-luigi-vs-argo-vs-mlflow-vs-kubeflow) Choosing a task orchestration tool
- [infoworld.com: 13 open source projects transforming AI and machine learning](https://www.infoworld.com/article/2336757/16-open-source-projects-transforming-ai-and-machine-learning.html) From deepfakes to natural language processing and more, the open source world is ripe with projects to support software development on the frontiers of artificial intelligence and machine learning.
- [towardsdatascience.com: From Dev to Deployment: An End to End Sentiment Classifier App with MLflow, SageMaker, and Streamlit](https://towardsdatascience.com/from-dev-to-deployment-an-end-to-end-sentiment-classifier-app-with-mlflow-sagemaker-and-119043ea4203) we’ll build an NLP app starting from DagsHub-MLflow, then diving into deployment in SageMaker and EC2 with the front end in Streamlit.
- [elconfidencial.com: La batalla entre Google y Meta que nadie esperaba: revolucionar la biología 🌟](https://www.elconfidencial.com/tecnologia/ciencia/2022-11-18/carrera-google-meta-revolucionar-biologia_3520865) El sistema AlphaFold de Google revela la estructura en 3D de las proteínas y ya es utilizado por miles de biólogos, pero Meta contraataca con otro algoritmo. ¿Cuál es mejor?
- [swirlai.substack.com: SAI #08: Request-Response Model Deployment - The MLOps Way, Spark - Executor Memory Structure and more... 🌟](https://swirlai.substack.com/p/sai-08-request-response-model-deployment)
- [about.gitlab.com: How is AI/ML changing DevOps?](https://about.gitlab.com/blog/how-is-ai-ml-changing-devops)
- [youtube: Making Friends with Machine Learning | Cassie Kozyrkov | playlist 🌟](https://www.youtube.com/playlist?list=PLRKtJ4IpxJpDxl0NTvNYQWKCYzHNuy2xG)
- [openai.com: Scaling Kubernetes to 7,500 nodes 🌟](https://openai.com/research/scaling-kubernetes-to-7500-nodes) **We’ve scaled Kubernetes clusters to 7,500 nodes, producing a scalable infrastructure for large models like GPT-3, CLIP, and DALL·E, but also for rapid small-scale iterative research such as Scaling Laws for Neural Language Models.**
- [huyenchip.com: Building LLM applications for production](https://huyenchip.com/2023/04/11/llm-engineering.html)
- [medium.com/@study.uttam: Main Challenges of Machine Learning](https://medium.com/@study.uttam/main-challenges-of-machine-learning-eb06dffac3da)
- [learn.microsoft.com: Machine Learning operations maturity model 🌟](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/mlops-maturity-model)
- [medium.com/ai-hero: Streamlining Machine Learning Operations (MLOps) with Kubernetes and Terraform](https://medium.com/ai-hero/streamlining-machine-learning-operations-with-kubernetes-and-terraform-41baad37998e) Leveraging Terraform to Simplify AWS EKS Cluster Setup for Exploring Declarative ML Tools
- [medium.com/@karanshingde: Machine Learning in Production— Your Comprehensive 101 Practical Guide](https://medium.com/@karanshingde/machine-learning-in-production-your-comprehensive-101-practical-guide-c7de0b5ad011)
- [marvelousmlops.substack.com: CI/CD for MLOps on GitLab (part 1)](https://marvelousmlops.substack.com/p/cicd-for-mlops-on-gitlab-part-1) Code your way to your first CI pipeline
- [medium.com/aiguys: MLOps: Serving AI apps to million users](https://medium.com/aiguys/mlops-serving-ai-to-million-users-c77ed718b7ed)
- [marvelousmlops.substack.com: How to sell MLOps in large Organizations](https://marvelousmlops.substack.com/p/how-to-sell-mlops-in-large-organizations)
- [marvelousmlops.substack.com: MLOps roadmap 2024](https://marvelousmlops.substack.com/p/mlops-roadmap-2024)
- [towardsdatascience.com: Deploying LLM Apps to AWS, the Open-Source Self-Service Way](https://towardsdatascience.com/deploying-llm-apps-to-aws-the-open-source-self-service-way-c54b8667d829) A step-by-step guide on deploying LlamaIndex RAGs to AWS ECS fargate
- [axelmendoza.com: The Ultimate Guide To ML Model Deployment In 2024](https://www.axelmendoza.com/posts/ml-model-deployment) Explore the top ML model deployment tools of 2024 with this comprehensive guide. Uncover insights on Vertex AI, AWS Sagemaker, Seldon, KServe for successful ML projects.
- [towardsdatascience.com: Build Machine Learning Pipelines with Airflow and Mlflow: Reservation Cancellation Forecasting](https://towardsdatascience.com/build-machine-learning-pipelines-with-airflow-and-mlflow-reservation-cancellation-forecasting-da675d409842) Learn how to create reproducible and ready-for-production Machine Learning pipelines through a Senior Machine Learning assignment
- [marvelousmlops.substack.com: Technical roles in Data Science: Who is doing what?](https://marvelousmlops.substack.com/p/technical-roles-in-data-science-who)
- [marvelousmlops.substack.com: Traceability & Reproducibility](https://marvelousmlops.substack.com/p/traceability-and-reproducibility)
- [marvelousmlops.substack.com: Learn Machine Learning and Neural Networks without Frameworks](https://www.freecodecamp.org/news/learn-machine-learning-and-neural-networks-without-frameworks)
- [==seattledataguy.substack.com: Data Engineering Vs Machine Learning Pipelines==](https://seattledataguy.substack.com/p/data-engineering-vs-machine-learning)
- [semaphoreci.com: Why Do We Need DevOps for ML Data?](https://semaphore.io/blog/devops-ml-data)
- [aiml.com: Large Language Models Quiz (Medium)](https://aiml.com/quizzes/deep-learning-large-language-models-quiz-medium)
- [==medium.com/@samiullah6799: Different Roles in MLOps==](https://medium.com/@samiullah6799/different-roles-in-mlops-0918de5321a4)
- [==dev.to/pavanbelagatti: Deploy Any AI/ML Application On Kubernetes: A Step-by-Step Guide!==](https://dev.to/pavanbelagatti/deploy-any-aiml-application-on-kubernetes-a-step-by-step-guide-2i37)
- [marvelousmlops.substack.com: Sharpen your cookiecutter: speed up repo creation with workflows](https://marvelousmlops.substack.com/p/sharpen-your-cookiecutter-speed-up)
- [decodingml.substack.com: How to ensure your models are fail-safe in production?](https://decodingml.substack.com/p/how-to-ensure-your-models-are-fail) Effectively monitor model serving stacks at scale, extracting key insights from their behaviour under large loads.
- [==freecodecamp.org: MLOps Course – Learn to Build Machine Learning Production Grade Projects==](https://www.freecodecamp.org/news/mlops-course-learn-to-build-machine-learning-production-grade-projects)
- [medium.com/@kevin30101999: Machine Learning Pipeline using Argo workflow 🌟](https://medium.com/@kevin30101999/machine-learning-pipeline-using-argo-workflow-be91feb07c41)

## MLOps Roadmap

- [==roadmap.sh: MLOps roadmap==](https://roadmap.sh/r?id=65a112f2b8633950ffcf38b6) Roadmap to learn about MLOps

<center markdown="1">

[![The MLOps Engineer — Production ML and LLMOps Platform Architecture by Nubenetes](images/nubenetes_mlops_engineer_platform_llmops_architecture.svg)](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/machine-learning-operations-v2)

</center>

> **Architectural Blueprint ([V2 MLOps Hub](/mlops/#architectural-blueprint-the-mlops-engineer-and-modern-mlops-and-llmops-platform-architecture) · [Azure MLOps Maturity Model](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/mlops-maturity-model) · [MLflow Docs](https://mlflow.org/docs/latest/)):** Vendor-neutral **6-layer MLOps and LLMOps platform architecture** (IaC foundation, Model Registry & Feature Store, CI/CD/CT pipelines, Managed/ACA/AKS serving matrix, LLMOps eval gates, and drift/FinOps observability), clean role boundaries vs. Data Science, AI Engineering, Data Engineering, and AI Apps Platform, plus a placeholder `mlops-release-pipeline.yaml` and 12-month maturity scorecard.

## Blogs

- [Marvelous MLOps Substack](https://marvelousmlops.substack.com)
- [decodingml.substack.com: Decoding ML Newsletter](https://decodingml.substack.com) Join for battle-tested content on designing, coding, and deploying production-grade ML & MLOps systems. Every week. For FREE.
  - **(2026)** [MAPS: Netflix's Multimodal Asset Personalization at Scale](https://netflixtechblog.com/maps-netflixs-multimodal-asset-personalization-at-scale-32f96320785e?source=rss----2615bd06b42e---4) 🌟 - Netflix describes MAPS, its multimodal asset personalization system that uses CLIP image embeddings and its in-house MediaFM foundation model to solve the cold-start problem.
  - **(2026)** [From User Sequences to Scaling Laws: A Multi-Stage Architecture for Meta's Ads Ranking](https://engineering.fb.com/2026/08/05/ml-applications/from-user-sequences-to-scaling-laws-a-multi-stage-architecture-for-metas-ads-ranking) 🌟 - A multi-stage sequence model that decouples heavy offline user modeling from lightweight online ranking tasks with predictable, LLM-style scaling laws.
  - **(2025)** [The Model That Didn't Exist, So You Made It Yourself](https://huggingface.co/blog/building-with-ml-intern) 🌟 - A practical engineering guide on creating and training a custom machine learning model from scratch.
  - **(2026)** [Rebuilding AUTOMATIC1111 with Gradio Workflow](https://huggingface.co/blog/gradio-workflow-1111) 🌟 - Recreating the complex stable-diffusion-webui feature set using the highly modular Gradio Workflow canvas.
  - **(2026)** [Wire It, Run It, Deploy It: AI Workflows in Gradio](https://huggingface.co/blog/gradio-workflow-guide) 🌟 - A comprehensive guide on designing, executing, and deploying advanced AI workflows directly within the Gradio interface.
  - **(2026)** [Record, train, and deploy from one place with Strands Agents, LeRobot, and Hugging Face Storage Buckets](https://huggingface.co/blog/amazon/strands-lerobot-streaming-data-loop) 🌟 - Walkthrough on building a continuous robotic data loop for training embodied AI without local data overhead.
  - **(2026)** [Making Knowledge Distillation Cheap Enough to Run at Scale](https://huggingface.co/blog/MultiverseComputingCAI/efficient-knowledge-distillation) 🌟 - Technical walkthrough of cost-effective LLM distillation techniques using offline top-K logits and a fused chunked KL loss function.
  - **(2026)** [Efficient MoE Training for Biological Foundation Models](https://developer.nvidia.com/blog/efficient-moe-training-for-biological-foundation-models) 🌟 - Explores techniques to scale biological foundation models using Mixture of Experts (MoE) architectures instead of dense transformers to reduce computational expense.
  - **(2026)** [GPU-Accelerated Clustering for Financial Instruments at Scale](https://developer.nvidia.com/blog/gpu-accelerated-clustering-for-financial-instruments-at-scale) 🌟 - A case study detailing how high-frequency algorithmic finance platforms leverage CUDA-optimized clustering to process millions of complex instruments in real-time.
  - **(2026)** [Measuring the Impact of Personalized Recommendations](https://netflixtechblog.com/measuring-the-impact-of-personalized-recommendations-4c26be3a4d96?source=rss----2615bd06b42e---4) 🌟 - Netflix outlines its hybrid methodology for causally measuring the value of its personalized recommendation system, using behavioral models and small-scale A/B tests.
  - **(2026)** [GenRecs Tokenization: Transforming Ads Recommendation at Meta with Stable Model Vocabulary](https://engineering.fb.com/2026/10/19/ml-applications/genrecs-tokenization-transforming-ads-recommendation-at-meta-with-stable-model-vocabulary) 🌟 - GenRecs Tokenization marks a paradigm shift in Meta's ads recommendation systems by establishing a stable model vocabulary across diverse feature sets.
  - **(2026)** [Transformers Model Integration Contracts (MIC)](https://huggingface.co/blog/transformers-mic) 🌟 - Hugging Face's proposed CI standard pairing shrunk CPU-runnable model fixtures with human-reviewed baselines to catch silent framework regressions.

## ML Infra

- [==youtube.com: Optimizing LLM Training with Airbnb's Next-Gen ML Platform==](https://www.youtube.com/watch?v=-sZvzW40NrM&ab_channel=Anyscale)
- [==Ray==](https://docs.ray.io/en/latest) is an open-source unified framework for scaling AI and Python applications. It provides the compute layer for parallel processing so that you don’t need to be a distributed systems expert.
  - **(2026)** [SilverTorch: Index as Model — A New Retrieval Paradigm for Recommendation Systems](https://engineering.fb.com/2026/05/26/ml-applications/silvertorch-index-as-model-new-retrieval-paradigm-recommendation-systems) 🌟 - Meta introduces SilverTorch, a unified PyTorch model-based system that replaces separate microservices for vector indexing, filtering, and scoring with a single GPU-optimized execution graph.
  - **(2026)** [GEM Training: How Meta Doubled the Efficiency of Its LLM-Scale Ads Foundation Model](https://engineering.fb.com/2026/08/03/ml-applications/training-gem-at-llm-scale-meta-ads-recommendation-foundation-model) 🌟 - Details on achieving 20-25% Model FLOPs Utilization (MFU) while scaling training FLOPs 4x by co-designing kernels, precision, parallelism, and networking.
  - **(2026)** [Meta's AI Storage Blueprint at Scale](https://engineering.fb.com/2026/07/01/data-infrastructure/metas-ai-storage-blueprint-at-scale) 🌟 - Meta unveils its next-generation AI storage blueprint engineered to feed massive multi-modal training clusters without I/O bottlenecks.
  - **(2025)** [Hugging Face ❤️ TorchTPU: TPUs, Natively](https://huggingface.co/blog/hf-torchtpu) 🌟 - Native PyTorch TPU support integration for Hugging Face models using TorchTPU.
  - **(2026)** [MPS in PyTorch 2.15](https://huggingface.co/blog/mps-pytorch-2-15) 🌟 - Deep dive into Metal Performance Shaders (MPS) enhancements for PyTorch 2.15 on Apple architectures.
  - **(2026)** [Async GRPO with LoRA across HF Jobs: a bucket, a proxy, and no NCCL](https://huggingface.co/blog/asyncgrpo-lora-hfjobs) 🌟 - A robust architecture for asynchronous GRPO training using LoRA and Hugging Face Jobs without requiring complex NCCL setups.
  - **(2026)** [Same Cluster, 33 Points More Utilization: What Changed Was the Order](https://huggingface.co/blog/Dharma-AI/gpu-management-pt2) 🌟 - A technical blog post on optimizing GPU cluster management and reducing idle times by switching from standard FIFO queues to constraint-aware allocation.
  - **(2026)** [Run AI workloads on any cloud, store on Hugging Face: zero-egress storage with SkyPilot](https://huggingface.co/blog/skypilot-hf-storage) 🌟 - A zero-egress multi-cloud architecture allowing datasets and models to be stored on HF and computed anywhere.
  - **(2026)** [Shipping a Trillion Parameters With a Hub Bucket: Delta Weight Sync in TRL](https://huggingface.co/blog/delta-weight-sync) 🌟 - Implementing Delta Weight Sync in the Transformer Reinforcement Learning (TRL) library for efficient massive model updates.
  - **(2026)** [How NVIDIA Minerva Turns Telemetry Chaos Into Peak GPU Yield](https://developer.nvidia.com/blog/how-nvidia-minerva-turns-telemetry-chaos-into-peak-gpu-yield) 🌟 - An introduction to NVIDIA Minerva, an AI-native AIOps platform designed to process massive telemetry data from AI factories and optimize hardware yield.
  - **(2026)** [Scaling NVIDIA TensorRT Performance Optimization Beyond a Single Build Route with the Global Performance Tuner, Part 2](https://developer.nvidia.com/blog/scaling-nvidia-tensorrt-performance-optimization-beyond-a-single-build-route-with-the-global-performance-tuner-part-2) 🌟 - Deep dive into the advanced modeling and scheduling mechanisms of the TensorRT 11.1 Global Performance Tuner for optimal GPU kernel translation.
  - **(2026)** [Scaling NVIDIA TensorRT Performance Optimization Beyond a Single Build Route with the Global Performance Tuner, Part 1](https://developer.nvidia.com/blog/scaling-nvidia-tensorrt-performance-optimization-beyond-a-single-build-route-with-the-global-performance-tuner-part-1) 🌟 - Explores the mathematical and architectural foundations of deep learning compiler optimization and introduces the TensorRT Global Performance Tuner.
  - **(2026)** [Deploying an HSTU Generative Recommender with NVIDIA Dynamo-Triton](https://developer.nvidia.com/blog/deploying-an-hstu-generative-recommender-with-nvidia-dynamo-triton) 🌟 - Explore the deployment of a Hierarchical Sequential Transduction Unit (HSTU) recommender model using NVIDIA Dynamo and Triton.
  - **(2026)** [How NVIDIA DSX MaxLPS Maximizes AI Factory Throughput and Efficiency](https://developer.nvidia.com/blog/how-nvidia-dsx-maxlps-maximizes-ai-factory-throughput-and-efficiency) 🌟 - DSX MaxLPS dynamically reallocates available energy across resources to deploy up to 40% more GPUs within a fixed power budget.
  - **(2026)** [Simplifying Model Serving Across Multiple GPUs with NVIDIA TensorRT Multi-Device Integration in NVIDIA Dynamo-Triton](https://developer.nvidia.com/blog/simplifying-model-serving-across-multiple-gpus-with-nvidia-tensorrt-multi-device-integration-in-nvidia-dynamo-triton) 🌟 - Learn how NVIDIA Dynamo-Triton orchestrates transformer RPCs across multiple GPUs to satisfy the immense memory and compute demands of generative AI inference.
  - **(2026)** [Benchmarking LLM Inference at Scale with AIPerf](https://developer.nvidia.com/blog/benchmarking-llm-inference-at-scale-with-aiperf) 🌟 - Deep dive into AIPerf, a load-generation tool that tests LLM inference under real-world queuing behaviors with Poisson arrival patterns and dynamic token variance.
  - **(2026)** [Scaling Federated Learning Across Docker, Kubernetes, and Slurm with NVIDIA FLARE](https://developer.nvidia.com/blog/scaling-federated-learning-across-docker-kubernetes-and-slurm-with-nvidia-flare) 🌟 - Demonstrates how NVIDIA FLARE 2.9 expands federated learning capabilities by enabling seamless worker execution across Docker, Kubernetes, and Slurm infrastructures.
  - **(2026)** [Restore LLM Inference Capacity in Seconds with Shadow Engine Recovery in NVIDIA Dynamo](https://developer.nvidia.com/blog/restore-llm-inference-capacity-in-seconds-with-shadow-engine-recovery-in-nvidia-dynamo) 🌟 - Bypass the cold restart process to restore failed LLM engines in seconds using NVIDIA Dynamo.
  - **(2026)** [Integrating Netflix's Foundation Model into Personalization applications](https://netflixtechblog.com/integrating-netflixs-foundation-model-into-personalization-applications-cf176b5860eb?source=rss----2615bd06b42e---4) 🌟 - An architectural deep-dive into how Netflix integrates large-scale foundation models into personalization applications using embeddings, subgraphs, and fine-tuning to meet strict latency constraints.
  - **(2026)** [Meta Andromeda: Powering the Next Generation of Ads Retrieval Through Model-System Co-Design](https://engineering.fb.com/2026/10/28/ml-applications/meta-andromeda-next-gen-ads-retrieval-gpu-co-design) 🌟 - Meta Andromeda represents a significant leap in ads retrieval architecture by leveraging deep model-system co-design optimized for GPU execution.
  - **(2026)** [Inside Prometheus: Meta’s Journey to a Gigawatt-Scale Supercluster](https://engineering.fb.com/2026/10/19/data-center-engineering/inside-prometheus-meta-gigawatt-scale-supercluster) 🌟 - Meta shares the engineering journey behind Prometheus, an unprecedented gigawatt-scale supercluster designed to train massive foundational models.
  - **(2024)** [4 MLOps Best Practices for Building AI Training Clusters](https://wf.coreweave.com/blog/mlops-best-practices-for-ai-training-clusters) 🌟 - Operational guide covering node health checks, continuous performance benchmarking, Slurm/Kubernetes workload orchestration, and lifecycle automation for GPU training clusters.
  - **(2026)** [Measure GPU Compute Efficiency at Scale with NVIDIA Tensor Flop Utilization](https://developer.nvidia.com/blog/measure-gpu-compute-efficiency-at-scale-with-nvidia-tensor-flop-utilization) 🌟 - Introduces Tensor Flop Utilization (TFU), a model-agnostic DCGM telemetry proxy for Model FLOPs Utilization (MFU) validated on 6,144 GB200 GPUs and 54.8M GPU-hours.
  - **(2026)** [Accelerating Reinforcement Learning Weight Refit with the Reshard Collective](https://developer.nvidia.com/blog/accelerating-reinforcement-learning-weight-refit-with-the-reshard-collective) 🌟 - Introduces NVIDIA's open-source NCCL M2N Reshard collective to eliminate redundant data movement when synchronizing weights between disaggregated RL training and inference GPUs.
  - **(2026)** [Keep Distributed Training Running with Automated Workload Recovery](https://developer.nvidia.com/blog/keep-distributed-training-running-with-automated-workload-recovery) 🌟 - Architectural overview of NVIDIA Recovery, an Apache 2.0 control-plane service automating detection, node isolation, and checkpoint restarts for distributed AI training.
  - **(2026)** [Why your fine-tuning job takes longer than the FLOPs say](https://huggingface.co/blog/Dharma-AI/predicting-fine-tuning-time) 🌟 - Empirical study of 272 production H200 SFT runs showing analytical FLOP estimates fail (R² = 0.31) while a pre-dispatch CatBoost predictor reaches R² = 0.98 for GPU scheduling.
  - **(2026)** [Design Once, Deploy at Scale: Building a Template-Driven ML Ecosystem](https://engineering.fb.com/2026/11/18/ml-applications/design-once-deploy-at-scale-template-driven-ml-ecosystem) 🌟 - Meta's Standard Model Templates modularize production ML configurations, cutting per-model engineering time by 92% across more than 5,000 technique-model deployments.

## Object Detection Libraries

- [medium.com/mlearning-ai: The Best Object Detection Libraries That I Work With](https://medium.com/mlearning-ai/the-best-object-detection-libraries-that-i-work-with-835428a1e01e)

## MLFlow

- https://mlflow.org
- [artifacthub.io: mlflow-server](https://artifacthub.io/packages/helm/mlflowserver/mlflow-server) A Helm chart for MLFlow On Kubernetes
- [pypi.org/project/airflow-provider-mlflow](https://pypi.org/project/airflow-provider-mlflow) An Apache Airflow provider to interact with MLflow using Operators and Hooks

## Kubeflow

- [kubeflow](https://www.kubeflow.org) The Machine Learning Toolkit for Kubernetes
- [infracloud.io: Machine Learning Orchestration on Kubernetes using Kubeflow](https://www.infracloud.io/blogs/machine-learning-orchestration-kubernetes-kubeflow)
- [blog.devgenius.io: Kubeflow Cloud Deployment (AWS)](https://blog.devgenius.io/kubeflow-cloud-deployment-aws-46f739ccbb32?gi=0d9f947f4fa3) How do you deploy Kubeflow on AWS? Kubeflow is resource-intensive and deploying it locally means that you might not have enough resources to run your end-to-end machine learning pipeline.you will learn how to deploy Kubeflow in AWS.
- [joseprsm.medium.com: How to build Machine Learning models that train themselves](https://joseprsm.medium.com/how-to-build-machine-learning-models-that-train-themselves-bbc87499ca5)
- [medium.com/dkatalis: Creating a Mutating Webhook for Great Good! Or: how to automatically provision Pods on a specific node pool](https://medium.com/dkatalis/creating-a-mutating-webhook-for-great-good-b21acb941207) how to automatically schedule Kubeflow pipeline Pods from any number of namespaces on dedicated GKE node pools
  - **(2026)** [Operating AI/ML Workloads on Kubernetes: A Headlamp Plugin for Kubeflow](https://kubernetes.io/blog/2026/07/13/introducing-headlamp-plugin-for-kubeflow) 🌟 - Kubernetes has quietly become the default platform for AI and machine learning. Managing these workflows requires specialized tooling.

## Flyte

- https://flyte.org
- [Union Cloud](https://www.union.ai) ML and Data Orchestration powered by Flyte
- [mlops.community: MLOps with Flyte: The Convergence of Workflows Between Machine Learning and Engineering](https://mlops.community/blog/mlops-with-flyte-the-convergence-of-workflows-between-machine-learning-and-engineering)
- [==Machine Learning in Production. What does an end-to-end ML workflow look like in production? (transcript)== 🌟🌟🌟](https://www.union.ai/blog-post/machine-learning-in-production) - [Play Recording](https://x.com/i/spaces/1ZkKzbXLekWKv)
    - Kelsey Hightower joined the @flyteorg team to discuss what ML looks like in the real world, from ingesting data to consuming ML models via an API.
    - @kelseyhightower You can't go swimming in a #data_lake if you actually can't swim, right? You're going to drown. 🏊‍♂️
    - @ketanumare Machine Learning products deteriorate in time. If you have the best model today it's not guaranteed to be the best model tomorrow.
    - @thegautam It's hard to verify models before you put them in production. We need our systems to be fully reproducible, which is why an #orchestration_tool is important, running multiple models in parallel.
    - @ketanumare We at @union_ai unify the extremely fragmented world of ML and give the choice to users when to use proprietary technology versus when to use open source. (1/2)
    - @ketanumare #Flyte makes it seamless to work on #kubernetes with spark jobs, and that's a big use case, but you can also use @databricks. Similarly, we are working on Ray and you can also use @anyscalecompute. (2/2)
    - @Ketanumare Most machine learning engineers are not distributed systems engineers. This becomes a challenge when you’re deploying models to production. Infrastructure abstraction is key to unlock your team’s potential.
    - @ketanumare on #Machine_Learning workflows: Creating Machine Learning workflows is a team sport. 🤝
    - @arnoxmp: A Machine Learning model is often a blackbox. If you encounter new data, do a test run first.
    - @fabio_graetz In classical software engineering the only thing that changes is the code, in a ML system the data can change. You need to version and test data changes.
    - @Forcebananza This is actually one of the reasons I really like using #Flyte. You can map a cell in a notebook to its own task, and they're really easy to compose and reuse and copy and paste around. (1/2)
    - @Forcebananza Jupyter notebooks are great for iterating, but moving more towards a standard software engineering workflow and making that easy enough for data scientists is really really important.(2/2)
    - @jganoff Taking snapshots of petabytes of data is expensive, there are tools that version a dataset without having to copy it. Having metadata separate from the data itself allows you to treat a version of a dataset as if it were code.
    - @SMT_Solvers In F500s it is mostly document OCR. Usually batch jobs - an API wouldn’t work - you need the binaries on the server even if it is a sidecar Docker container. One org (not mine) blows $$ doing network transfer from AWS to GCP when GCP could license their OCR in a container.
    - @Forcebananza Flyte creates a way for all these teams to work together partially because writing workflows, writing reusable components… is actually simple enough for data scientists and data engineers to work with.
    - @kelseyhightower We're now at a stage where we can start to leverage systems like https://flyte.org to give us more of an opinionated end-to-end workflow. What we call #ML can become a real discipline where practitioners can use a common set of terms and practices.
- [stackoverflow.com: How is Flyte tailored to "Data and Machine Learning"?](https://stackoverflow.com/questions/72657318/how-is-flyte-tailored-to-data-and-machine-learning)
- [union.ai: Production-Grade ML Pipelines: Flyte™ vs. Kubeflow](https://www.union.ai/blog-post/production-grade-ml-pipelines-flyte-vs-kubeflow) Kubeflow and Flyte are both production-grade, Kubernetes-native orchestrators for machine learning. Which is best for ML engineers? Check out this head-to-head comparison.
- [mlops.community: MLOps Simplified: orchestrating ML pipelines with infrastructure abstraction. Enabled by Flyte](https://mlops.community/blog/flyte-mlops-simplified)
- [medium.com/@timleonardDS: Who Let the DAGs out? Register an External DAG with Flyte (Chapter 3)](https://medium.com/@timleonardDS/who-lets-the-dags-out-register-an-external-dag-with-flyte-chapter-3-bad0ea781119)

## AWS ML

- [aws.amazon.com: MLOps foundation roadmap for enterprises with Amazon SageMaker](https://aws.amazon.com/blogs/machine-learning/mlops-foundation-roadmap-for-enterprises-with-amazon-sagemaker)
- [aws.amazon.com: Promote pipelines in a multi-environment setup using Amazon SageMaker Model Registry, HashiCorp Terraform, GitHub, and Jenkins CI/CD](https://aws.amazon.com/blogs/machine-learning/promote-pipelines-in-a-multi-environment-setup-using-amazon-sagemaker-model-registry-hashicorp-terraform-github-and-jenkins-ci-cd)
  - **(2026)** [From Hugging Face to Amazon SageMaker Studio in one click](https://huggingface.co/blog/amazon/one-click-to-sagemaker-studio) 🌟 - Seamlessly deploy open-weight models from the Hugging Face Hub directly into Amazon SageMaker Studio.
  - **(2026)** [Amazon SageMaker AI](https://aws.amazon.com/sagemaker/ai) 🌟 - Fully managed machine learning and foundation model platform featuring SageMaker Unified Studio and SageMaker HyperPod for resilient distributed GPU training on Amazon EKS.
  - **(2026)** [AI on Amazon EKS Blueprints](https://github.com/awslabs/ai-on-eks) 🌟 - Tested production blueprints, Terraform modules, and Helm stacks for running distributed AI/ML training and vLLM/Ray inference workloads on Amazon Elastic Kubernetes Service (EKS).
  - **(2026)** [Introducing managed cluster extensions for observability and user management in Amazon SageMaker HyperPod Slurm](https://aws.amazon.com/blogs/machine-learning/introducing-managed-cluster-extensions-for-observability-and-user-management-in-amazon-sagemaker-hyperpod-slurm) 🌟 - Replace brittle Slurm lifecycle scripts with declarative, schema-validated cluster extensions for GPU/EFA observability and Active Directory user management on SageMaker HyperPod.
  - **(2026)** [Introducing enhanced infrastructure observability in Amazon SageMaker HyperPod](https://aws.amazon.com/blogs/machine-learning/introducing-enhanced-observability-in-amazon-sagemaker-hyperpod-to-diagnose-gpu-training-issues) 🌟 - Pinpoint straggler GPUs, XID/ECC faults, and EFA network bottlenecks across EKS and Slurm training clusters using CloudWatch DetectGroupOutliers and DCGM telemetry.

## Azure ML

- [docs.microsoft.com: MLflow and Azure Machine Learning](https://learn.microsoft.com/en-us/azure/machine-learning/concept-mlflow?view=azureml-api-2) One of the open-source projects that has made #ML better is MLFlow. Microsoft is expanding support for APIs, no-code deployment for MLflow models in real-time/batch managed inference, curated MLflow settings, and CLI v2 integrations.
- [bea.stollnitz.com: Creating batch endpoints in Azure ML](https://bea.stollnitz.com/blog/aml-batch-endpoint)
    - Suppose you’ve trained a machine learning model to accomplish some task, and you’d now like to provide that model’s inference capabilities as a service. Maybe you’re writing an application of your own that will rely on this service, or perhaps you want to make the service available to others. This is the purpose of endpoints — they provide a simple web-based API for feeding data to your model and getting back inference results.
    - Azure ML currently supports three types of endpoints: batch endpoints, Kubernetes online endpoints, and managed online endpoints. I’m going to focus on batch endpoints in this post, but let me start by explaining how the three types differ.
- [blog.devops.dev: Mastering Machine Learning at Scale with Azure Machine Learning](https://blog.devops.dev/mastering-machine-learning-at-scale-with-azure-machine-learning-dfaa4bf4353c?gi=58f9c2754591) Accelerate Model Development, Deployment, and Monitoring at Scale
- [youtube: Deploy Convolutional Neural Network (CNN) on Azure with Python | Deep Learning Deployment | MLOPS](https://www.youtube.com/watch?v=6sqGxVI3X1w)
- [==learn.microsoft.com: Azure Well-Architected Framework perspective on Azure Machine Learning==](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-machine-learning)
  - **(2026)** [Microsoft Azure AI Foundry](https://ai.azure.com) 🌟 - Unified enterprise AI application and MLOps platform combining the Foundry Model Catalog, Azure AI Agent Service, Managed Compute, and AKS-attached Kubernetes compute targets.
  - **(2026)** [KAITO: Kubernetes AI Toolchain Operator](https://github.com/kaito-project/kaito) 🌟 - CNCF Sandbox operator originated by Microsoft Azure that automates open-weight LLM inference, fine-tuning, and GPU node provisioning on AKS and upstream Kubernetes.

## Databricks

- [marvelousmlops.substack.com: Model serving architectures on Databricks](https://marvelousmlops.substack.com/p/model-serving-architectures-on-databricks)
- [medium.com/sync-computing: Top 9 Lessons Learned about Databricks Jobs Serverless](https://medium.com/sync-computing/top-9-lessons-learned-about-databricks-jobs-serverless-41a43e99ded5) We test the latest Databricks Jobs serverless feature and present our pros and cons to help you make the best decision
  - **(2026)** [Databricks Mosaic AI](https://www.databricks.com/product/artificial-intelligence) 🌟 - Unified Data Intelligence platform for building, evaluating, and governing enterprise AI agents, RAG vector indexes, and fine-tuned models directly alongside Lakehouse data with MLflow 3.0.

## KServe Cloud Native Model Server

- [thenewstack.io: KServe: A Robust and Extensible Cloud Native Model Server](https://thenewstack.io/kserve-a-robust-and-extensible-cloud-native-model-server)
- [medium.com/bakdata: Scalable Machine Learning with Kafka Streams and KServe](https://medium.com/bakdata/scalable-machine-learning-with-kafka-streams-and-kserve-85308858d867) In this blog post, you'll learn how to use Apache Kafka and Kafka Streams in combination with the KServe inference platform for an easy integration of ML models with data streams

## Data Science

- [analyticsvidhya.com: Bring DevOps To Data Science With MLOps](https://www.analyticsvidhya.com/blog/2021/04/bring-devops-to-data-science-with-continuous-mlops)
- [analyticsindiamag.com: Is coding necessary to work as a data scientist?](https://analyticsindiamag.com/ai-highlights/is-coding-necessary-to-work-as-a-data-scientist) Non-programmers with a no-coding background can have a glorious career in data science and programming, and coding knowledge is more like a skill and not a criterion.
- [redhat.com: Introducing Red Hat OpenShift Data Science](https://www.redhat.com/en/blog/introducing-red-hat-openshift-data-science)
- [redhat.com: Bring Your Own Knowledge - Automation Intelligent Assistant (RAG)](https://www.redhat.com/en/blog/bring-your-own-knowledge-automation-intelligent-assistant)
- [towardsdatascience.com: From DevOps to MLOPS: Integrate Machine Learning Models using Jenkins and Docker](https://towardsdatascience.com/from-devops-to-mlops-integrate-machine-learning-models-using-jenkins-and-docker-79034dbedf1) How to automate data science code with Jenkins and Docker: MLOps = ML + DEV + OPS
  - **(2026)** [Predicting Risk in Content Launches: How Data-Driven Insights can Transform Launch Planning](https://netflixtechblog.com/predicting-risk-in-content-launches-how-data-driven-insights-can-transform-launch-planning-587b1f2de928?gi=783a201a0e41&source=rss----2615bd06b42e---4) 🌟 - How Netflix leverages predictive modeling and historical signals to forecast schedule slips in content launches.

## Machine Learning workloads in kubernetes using Nix and NVIDIA. Running NVIDIA GPUs on Kubernetes

- **(2026)** [==NVIDIA Academy: AI Enterprise Deployment on BareMetal Kubernetes (`course:15140020`)==](https://www.nvidia.com/en-us/training/academy/course-detail/?id=course:15140020) 🌟 - **`$100` (~`€92.00`)**, `3h 02m`. Scenario-based hands-on course deploying bare-metal Kubernetes, configuring NVIDIA AI Enterprise and GPU Operator runtimes, and validating a production RAG stack.
- **(2026)** [==NVIDIA Academy: Run:ai Platform Deployment (`course:15853437`)==](https://www.nvidia.com/en-us/training/academy/course-detail/?id=course:15853437) 🌟 - **`$50` (~`€46.00`)**, `3h 08m`, Completion Certificate. End-to-end interactive Kubernetes GPU scheduling and Run:ai platform installation, configuration, and verification lab.
- **(2026)** [==NVIDIA Academy: AI Infrastructure and Operations Fundamentals (`course:15139841`)==](https://www.nvidia.com/en-us/training/academy/course-detail/?id=course:15139841) 🌟 - **`$50` (~`€46.00`)**, `7h 25m`. Modern enterprise curriculum replacing retired *Intro to AI in the Data Center*.
  - **(2026)** [AI Infrastructure and Operations Fundamentals Course and NCA-AIIO Exam Bundle (`course:16071291`)](https://www.nvidia.com/en-us/training/academy/course-detail/?id=course:16071291) - **`$150` (~`€138.00`)** bundle with NCA-AIIO Associate Exam voucher.
- **(2026)** [NVIDIA DLI: Find the Bottleneck: Optimize AI Pipelines With Nsight Systems (`S-AC-14`)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-AC-14+V1) - **`$30` (~`€27.60`)**, `3h`, Technical - Advanced. GPU/CPU execution profiling with NVIDIA Nsight Systems to diagnose pipeline, kernel, and data-loading bottlenecks.
- **(2026)** [NVIDIA DLI: Fundamentals of Accelerated Computing with CUDA Python (`S-AC-10`)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-AC-10+V1) 🌟 - **`$90` (~`€82.80`)**, `8h`, Assessment Certificate. Numba JIT CUDA kernel programming and GPU memory optimization for Python compute workloads.

- [canvatechblog.com: Supporting GPU-accelerated Machine Learning with Kubernetes and Nix](https://www.canva.dev/blog/engineering/supporting-gpu-accelerated-machine-learning-with-kubernetes-and-nix) you'll learn how to package and run machine learning workloads in Kubernetes using Nix and NVIDIA
    - [Nix](https://nix.dev/manual/nix/2.28)
    - [github.com/NVIDIA/nvidia-docker: NVIDIA/nvidia-docker/volumes.go](https://github.com/NVIDIA/nvidia-docker/blob/8c0eeba474cace48fdb8216f518063db2bd2d4d1/tools/src/nvidia/volumes.go#L103) NVIDIA’s documentation is disappointingly evasive on what the “driver” is, but we find a good answer in their official source code.
- [==catalog.ngc.nvidia.com: NVIDIA GPU Operator - Helm chart== 🌟🌟🌟](https://catalog.ngc.nvidia.com/orgs/nvidia/-/helm-charts/gpu-operator/-?_lr=1)
- [jimangel.io: A Practical Guide to Running NVIDIA GPUs on Kubernetes](https://www.jimangel.io/posts/nvidia-rtx-gpu-kubernetes-setup) Setup an NVIDIA RTX GPU on bare-metal Kubernetes, covering driver installation on Ubuntu 22.04, configuration, and troubleshooting.
- [huggingface.co: Implementing Fractional GPUs in Kubernetes with Aliyun Scheduler](https://huggingface.co/blog/NileshInfer/implementing-fractional-gpus-in-kubernetes)
  - **(2026)** [Topology-Aware Workload Scheduling with NVIDIA Topograph](https://developer.nvidia.com/blog/topology-aware-workload-scheduling-with-nvidia-topograph) 🌟 - An introduction to NVIDIA Topograph, an open-source toolkit that publishes cluster network topology for schedulers like Kubernetes and Slurm to optimize GPU workload placement in power-limited AI factories.

## Meta LLama

- [medium.com/@bchenjh: Distributed full fine-tuning of Llama2 on Kubernetes](https://medium.com/@bchenjh/full-fine-tuning-of-llama2-on-kubernetes-a983e1eb2259)
- [==github.com/meta-llama/llama-recipes==](https://github.com/meta-llama/llama-cookbook)

## Other Tools

- [bodywork-ml/bodywork-core: Bodywork](https://github.com/bodywork-ml/bodywork-core) is a command line tool that deploys machine learning pipelines to Kubernetes. It takes care of everything to do with containers and orchestration, so that you don't have to. **It is a more lightweight and simpler alternative when compared to tools like KubeFlow**
- [learn.iterative.ai: Iterative Tools for Data Scientists & Analysts](https://learn.iterative.ai) All the things you need to know to take you from your notebook to production with Iterative tools!
- VSCode DVC:
    - [DVC](https://marketplace.visualstudio.com/items?itemName=Iterative.dvc) Machine learning experiment management with tracking, plots, and data versioning.
    - [docs.microsoft.com: Machine Learning Experimentation in VS Code with DVC Extension](https://learn.microsoft.com/en-us/shows/vs-code-livestreams/machine-learning-experimentation-in-vs-code-with-dvc-extension)
- [tensorchord/envd: Reproducible development environment for AI/ML 🌟](https://github.com/tensorchord/envd) envd (ɪnˈvdɪ) is a command-line tool that helps you create the container-based development environment for AI/ML. https://envd.tensorchord.ai/
- [postgresml/postgresml 🌟](https://github.com/postgresml/postgresml) PostgresML is an end-to-end machine learning system. It enables you to train models and make online predictions using only SQL, without your data ever leaving your favorite database.
- [blog.devgenius.io: Training model with Jenkins using docker: MLOPS](https://blog.devgenius.io/training-model-with-jenkins-using-docker-mlops-b18579ddb677?gi=8bff000e0f9c)
- [vaex.io](https://vaex.io) An ML Ready Fast DataFrame for Python
    - https://pypi.org/project/vaex/
- [thenewstack.io: 7 Must-Have Python Tools for ML Devs and Data Scientists 🌟](https://thenewstack.io/7-must-have-python-tools-for-ml-devs-and-data-scientists) Python has an easy learning curve, however there are a range of development tools to consider if you're to use Python to its full potential.
- [github.com/SymbioticLab/Oobleck: Oobleck - Resilient Distributed Training Framework](https://github.com/SymbioticLab/Oobleck) - [techxplore.com: Open-source training framework increases the speed of large language model pre-training when failures arise](https://techxplore.com/news/2023-12-open-source-framework-large-language-pre-training.html)
- [github.com/CASIA-IVA-Lab/FastSAM](https://github.com/CASIA-LMC-Lab/FastSAM) Fast Segment Anything
- [github.com/VikParuchuri/surya](https://github.com/datalab-to/surya) Accurate line-level text detection and recognition (OCR) in any language
- [github.com/aimhubio/aim](https://github.com/aimhubio/aim) An easy-to-use & supercharged open-source experiment tracker. Aim logs your training runs and any AI Metadata, enables a beautiful UI to compare, observe them and an API to query them programmatically.
- [==github.com/XuehaiPan/nvitop== 🌟](https://github.com/XuehaiPan/nvitop) **An interactive NVIDIA-GPU process viewer and beyond, the one-stop solution for GPU process management**
- [==github.com/Netflix/metaflow== 🌟](https://github.com/Netflix/metaflow) **Build and manage real-life ML, AI, and data science projects with ease!**
- [github.com/decodingml: Real-time news search engine using Upstash Kafka and Vector DB](https://github.com/decodingai-magazine/articles-code/tree/main/articles/ml_system_design/real_time_news_search_with_upstash_kafka_and_vector_db)
- [zenml.io: ZenML](https://www.zenml.io)
    - [zenml.io/integrations: Explore the MLOps Landscape with ZenML](https://www.zenml.io/integrations) ZenML integrates with many different third-party tools. Once code is organized into a ZenML pipeline, you can supercharge your ML workflows with the best-in-class solutions from various MLOps areas.
    - [registry.terraform.io/modules/zenml-io/zenml-stack](https://registry.terraform.io/modules/zenml-io/zenml-stack)
  - **(2026)** [Run Forking Now Available in Weights and Biases Models](https://wf.coreweave.com/blog/run-forking-is-now-generally-available-in-weights-biases-models-builder-resource-center) 🌟 - General availability of step-level experiment branching in W&B Models for non-destructive hyperparameter exploration and training recovery.

## Debugging ML Jobs

- [betterprogramming.pub: Attach a Visual Debugger to ML-training Jobs on Kubernetes](https://betterprogramming.pub/attach-a-visual-debugger-to-ml-training-jobs-on-kubernetes-eb9678389f1f)
    - As machine learning models grow in size and complexity, cloud resources are more and more often required for training. However, debugging training jobs running in the cloud can be time-consuming and challenging. In this blog post, we’ll explore how to attach a visual debugger in VSCode to a remote deep learning training environment, making debugging simpler and more efficient.
    - you'll deploy a local Kubernetes cluster with k3d, install the MLOps workflow orchestration engine Flyte, create a simple training workflow, and finally visually debug it using VSCode and debugpy
  - **(2026)** [Making Failure Diagnosis Reliable with Pensive AI](https://netflixtechblog.com/making-failure-diagnosis-reliable-with-pensive-ai-6b0811a1c015?source=rss----2615bd06b42e---4) 🌟 - Netflix's Pensive system automatically diagnoses failed data and ML workloads, recommending retries or code fixes at scale.
  - **(2026)** [Diagnose Distributed AI Workload Failures with NVIDIA Attribution](https://developer.nvidia.com/blog/diagnose-distributed-ai-workload-failures-with-nvidia-attribution) 🌟 - Introduction to NVIDIA Attribution, an open-source diagnostic engine that correlates distributed GPU logs, telemetry, and scheduler state into structured root-cause verdicts.

## Samples

- [fepegar/vesseg](https://github.com/fepegar/vesseg) Brain vessel segmentation using 3D convolutional neural networks
- [github.com/10tanmay100: MEDICAL-DATA-PROJECT-END2END-WITH-FEW-MLOPS](https://github.com/10tanmay100/MEDICAL-DATA-PROJECT-END2END-WITH-FEW-MLOPS) We are on a mission to transform medical data into actionable insights using the power of machine learning. Whether you are a data scientist, healthcare professional, or an enthusiast in the field, your contributions and ideas are invaluable to us. Join us in making a difference!

## ML Courses

- **(2026)** [==AI Courses, NVIDIA DLI/Academy and Alternatives Hub==](elearning.md#ai-courses) 🌟 - Complete Nubenetes guide comparing current 2026 NVIDIA DLI/Academy/NVDLI courses (with EUR/USD pricing and retired-course audit) against Hugging Face, Anthropic Academy, Microsoft, DeepLearning.AI, Google, and fast.ai.
- **(2026)** [Practical Deep Learning for Coders (fast.ai)](https://course.fast.ai) 🌟 - **Free (`$0` / `€0.00`)**. Industry-renowned code-first PyTorch deep learning curriculum covering vision, tabular, NLP, and stable diffusion from scratch.
- **(2026)** [DeepLearning.AI Courses Portal](https://www.deeplearning.ai/courses) 🌟 - **Free video audit (`$0` / `€0.00`)**; Pro membership **`$30/mo` (~`€27.60/mo`)** or **`$25/mo` billed `$300/yr` (~`€276.00/yr`)** for interactive graded labs and certificates.

- [==dair-ai/ML-Course-Notes: ML Course Notes== 🌟](https://github.com/dair-ai/ML-Course-Notes) 🎓 Sharing course notes on all topics related to machine learning, NLP, and AI.

## ML Competitions and Challenges

- [Kaggle Competitions](https://www.kaggle.com/competitions)
- [kaggle.com: Sports Car Prices dataset](https://www.kaggle.com/datasets/rkiattisak/sports-car-prices-dataset)
    - [Sport Car Price Prediction.ipynb](https://colab.research.google.com/drive/1m6ZjIJBxU20kxI9zTZqeMEVSq1FL0pNa?usp=sharing)
- [isic-archive.com](https://www.isic-archive.com)
- [freecodecamp.org: How to Download a Kaggle Dataset Directly to a Google Colab Notebook](https://www.freecodecamp.org/news/how-to-download-kaggle-dataset-to-google-colab)

## Polls

??? note "Click to expand!"

	<center markdown="1">

	[![MLOps Workflow Scheduler Poll](images/mlops_workflow_scheduler_poll.png)](https://www.linkedin.com/feed/update/urn:li:activity:6923979009311559680)

	</center>

## Tweets

<details>
  <summary>Click to expand!</summary>

<center markdown="1">

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">To my JVM friends looking to explore Machine Learning techniques - you don’t necessarily have to learn Python to do that. There are libraries you can use from the comfort of your JVM environment. 🧵👇</p>&mdash; Maria Khalusova (@mariaKhalusova) <a href="https://twitter.com/mariaKhalusova/status/1331982686819389440?ref_src=twsrc%5Etfw">November 26, 2020</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">You don&#39;t need to go to a university to learn machine learning - you can do it from your living room, for completely free.<br><br>Here is an extensive list of curated free courses and tutorials, from beginner to advanced. ↓<br><br>(Trust me, you want to bookmark this tweet.)</p>&mdash; Tivadar Danka (@TivadarDanka) <a href="https://twitter.com/TivadarDanka/status/1440281314398138373?ref_src=twsrc%5Etfw">September 21, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">I started taking data science courses last year, after studying and coding for at least 10 hours 6 days a week and doing several ML projects alongside data analysis projects, I finally got my first data analyst offer from a Nigerian bank last week after countless rejections</p>&mdash; Sam (@SamsonTontoye) <a href="https://twitter.com/SamsonTontoye/status/1495292044109131785?ref_src=twsrc%5Etfw">February 20, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">Deep Neural Networks are used for many applications. One I&#39;m particularly fond of is medical imaging. A trained model can process the input thanks to the activation functions propagating through a network of perceptrons and generating the output of interest.<a href="https://twitter.com/hashtag/NeuralNets?src=hash&amp;ref_src=twsrc%5Etfw">#NeuralNets</a> <a href="https://twitter.com/hashtag/Medical?src=hash&amp;ref_src=twsrc%5Etfw">#Medical</a> <a href="https://t.co/vPwm0TfHnn">pic.twitter.com/vPwm0TfHnn</a></p>&mdash; Valerio Pergola (@valerio_pergola) <a href="https://twitter.com/valerio_pergola/status/1544644935093215235?ref_src=twsrc%5Etfw">July 6, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr"><a href="https://twitter.com/hashtag/3D?src=hash&amp;ref_src=twsrc%5Etfw">#3D</a> intracranial artery segmentation using a convolutional neural networks <a href="https://twitter.com/hashtag/CNN?src=hash&amp;ref_src=twsrc%5Etfw">#CNN</a> - <a href="https://twitter.com/hashtag/opensource?src=hash&amp;ref_src=twsrc%5Etfw">#opensource</a> &gt; <a href="https://t.co/Z2WDp2UOl3">https://t.co/Z2WDp2UOl3</a> | <a href="https://twitter.com/hashtag/python?src=hash&amp;ref_src=twsrc%5Etfw">#python</a> <a href="https://twitter.com/hashtag/TensorFlow?src=hash&amp;ref_src=twsrc%5Etfw">#TensorFlow</a> <a href="https://twitter.com/hashtag/DeepLearning?src=hash&amp;ref_src=twsrc%5Etfw">#DeepLearning</a> <a href="https://twitter.com/hashtag/MachineLearning?src=hash&amp;ref_src=twsrc%5Etfw">#MachineLearning</a> <a href="https://twitter.com/hashtag/Nvidia?src=hash&amp;ref_src=twsrc%5Etfw">#Nvidia</a> <a href="https://twitter.com/hashtag/GPU?src=hash&amp;ref_src=twsrc%5Etfw">#GPU</a> <a href="https://twitter.com/hashtag/brain?src=hash&amp;ref_src=twsrc%5Etfw">#brain</a> <a href="https://twitter.com/hashtag/medical?src=hash&amp;ref_src=twsrc%5Etfw">#medical</a> <a href="https://twitter.com/hashtag/conda?src=hash&amp;ref_src=twsrc%5Etfw">#conda</a> <a href="https://twitter.com/hashtag/Neurology?src=hash&amp;ref_src=twsrc%5Etfw">#Neurology</a> <a href="https://twitter.com/hashtag/Artificial_Intelligence?src=hash&amp;ref_src=twsrc%5Etfw">#Artificial_Intelligence</a> <a href="https://twitter.com/hashtag/medical_imaging?src=hash&amp;ref_src=twsrc%5Etfw">#medical_imaging</a> <a href="https://twitter.com/hashtag/Nifti?src=hash&amp;ref_src=twsrc%5Etfw">#Nifti</a> <a href="https://t.co/eKrBBuFxSy">pic.twitter.com/eKrBBuFxSy</a></p>&mdash; NewUlmDesign (@ulmdesign) <a href="https://twitter.com/ulmdesign/status/1545091486475223041?ref_src=twsrc%5Etfw">July 7, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="zxx" dir="ltr"><a href="https://t.co/WxspfKvLFS">https://t.co/WxspfKvLFS</a></p>&mdash; nubenetes (@nubenetes) <a href="https://twitter.com/nubenetes/status/1550543229799477248?ref_src=twsrc%5Etfw">July 22, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr"><a href="https://twitter.com/kelseyhightower?ref_src=twsrc%5Etfw">@kelseyhightower</a> We&#39;re now at a stage where we can start to leverage systems like <a href="https://twitter.com/hashtag/Flyte?src=hash&amp;ref_src=twsrc%5Etfw">#Flyte</a> to give us more of an opinionated end-to-end workflow. What we call <a href="https://twitter.com/hashtag/ML?src=hash&amp;ref_src=twsrc%5Etfw">#ML</a> can become a real discipline where practitioners can use a common set of terms and practices.<a href="https://twitter.com/hashtag/KelseyTakesFlyte?src=hash&amp;ref_src=twsrc%5Etfw">#KelseyTakesFlyte</a> <a href="https://twitter.com/hashtag/MLOps?src=hash&amp;ref_src=twsrc%5Etfw">#MLOps</a></p>&mdash; Flyte (@flyteorg) <a href="https://twitter.com/flyteorg/status/1550543758764044288?ref_src=twsrc%5Etfw">July 22, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">If you&#39;re not utilizing AI, you&#39;re falling behind. <br><br>Here are 7 free AI tools that&#39;ll save you hours of work:</p>&mdash; Nikki Siapno (@NikkiSiapno) <a href="https://twitter.com/NikkiSiapno/status/1584477023346470912?ref_src=twsrc%5Etfw">October 24, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">Machine Learning will be one of the most sought-after professions this decade.<br><br>Learn &amp; practice ML for free with these outstanding resources and earn certificates for your resume:</p>&mdash; Simon (@simonholdorf) <a href="https://twitter.com/simonholdorf/status/1629377400273338369?ref_src=twsrc%5Etfw">February 25, 2023</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">Building robust <a href="https://twitter.com/hashtag/data?src=hash&amp;ref_src=twsrc%5Etfw">#data</a> and <a href="https://twitter.com/hashtag/ML?src=hash&amp;ref_src=twsrc%5Etfw">#ML</a> pipelines by tapping into the power of multiple tools and integrating them should not be a challenging task.<br><br>With Flyte, you can simplify the entire process of developing data and ML pipelines through access to more than 30 integrations. ✨ <a href="https://t.co/UBege732tQ">pic.twitter.com/UBege732tQ</a></p>&mdash; Flyte (@flyteorg) <a href="https://twitter.com/flyteorg/status/1633771669566238723?ref_src=twsrc%5Etfw">March 9, 2023</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

</center>
</details>

## NVIDIA Nemotron
  - **(2026)** [Post-Training NVIDIA Nemotron to Increase Accuracy in Your Scientific Domain](https://developer.nvidia.com/blog/post-training-nvidia-nemotron-to-increase-accuracy-in-your-scientific-domain) 🌟 - End-to-end post-training recipe using NeMo Gym and NeMo RL to adapt Nemotron models for scientific domains via distillation warm-starts and experimental-data RL.

## NVIDIA Cosmos
  - **(2026)** [Build Training-Ready Physical AI Datasets with Two Prompts in NVIDIA Cosmos](https://developer.nvidia.com/blog/build-training-ready-physical-ai-datasets-with-two-prompts-in-nvidia-cosmos) 🌟 - Guide to orchestrating synthetic physical AI dataset curation, augmentation, and labeling via coding agents using NVIDIA Cosmos Data Factory blueprints and Apache 2.0 Cosmos Dataset Search.
