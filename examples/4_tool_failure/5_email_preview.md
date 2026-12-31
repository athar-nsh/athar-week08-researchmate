Status: preview

Subject: Comparing AWS, Azure, and Google Cloud for AI Deployment

This report compares documented deployment and inference options, enterprise security controls, and cost and monitoring considerations across AWS, Microsoft Azure, and Google Cloud. It highlights differences in GPU availability, autoscaling, cold starts, and billing models across managed endpoints and container-based services. It also summarizes documented security controls and Microsoft Foundry’s billing and monitoring features. The report notes important research gaps, including managed AI and model options, cross-cloud pricing, and support-plan details.

---

# Comparing Cloud Platforms for Deploying AI Applications

**Summary:** The documented options range from managed inference endpoints to container-based services, with autoscaling available across the deployment paths described. GPU support, scaling behavior, security controls, and billing models differ by service.

## Introduction

This report compares the documented application deployment and inference options, enterprise security controls, and cost and monitoring considerations for AWS, Microsoft Azure, and Google Cloud.

## Main findings

### Application deployment and inference

- Amazon SageMaker AI offers managed real-time endpoints as well as serverless and asynchronous inference; its serverless option scales automatically but does not support GPUs and may have cold starts after idle periods. [[1]](https://docs.aws.amazon.com/sagemaker/latest/dg/serverless-endpoints.html)
- Azure Machine Learning managed online endpoints support CPU or GPU inference, configurable autoscaling through Azure Monitor, and traffic routing among deployments. [[2]](https://learn.microsoft.com/en-us/azure/machine-learning/concept-endpoints-online)
- Cloud Run supports containerized inference with NVIDIA L4 and RTX PRO 6000 Blackwell GPUs, can scale GPU services to zero, and documents instance startup of about five seconds; its GPU autoscaling uses CPU and request concurrency rather than GPU utilization. [[3]](https://docs.cloud.google.com/run/docs/configuring/services/gpu)
- Azure Container Apps supports serverless GPU workloads using NVIDIA A100 and T4 accelerators, with automatic scaling, per-second billing, and scale-to-zero; GPU availability is limited to specified workload profiles and regions. [[4]](https://learn.microsoft.com/azure/container-apps/gpu-serverless-overview)
- AWS ECS Express Mode provisions a Fargate service with networking, load balancing, monitoring, and autoscaling, while Azure Container Apps can host event-driven Azure Functions alongside other application components. [[5]](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-work.html) [[6]](https://learn.microsoft.com/en-us/azure/azure-functions/functions-container-apps-hosting)

### Enterprise security and governance

- AWS guidance recommends least-privilege permissions for model invocation and guardrail administration, and Bedrock invocation logging can record supported request and response data for investigation and audit when configured. [[7]](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture-generative-ai/model-inference.html) [[10]](https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html)
- Microsoft Foundry supports managed identities, private endpoints or selected-network access, and customer-managed keys for at-rest encryption. [[8]](https://learn.microsoft.com/en-us/azure/ai-services/multi-service-resource)
- Google's Gemini security documentation lists customer-managed encryption keys and VPC Service Controls among the controls available for the Gemini platform. [[9]](https://docs.cloud.google.com/gemini/platform/machine-learning/security-controls)

### Cost and monitoring

- Microsoft Foundry documents pay-as-you-go, commitment-tier, provisioned-throughput, and batch billing models, with dependent resources such as storage, Azure AI Search, and Application Insights billed separately. [[12]](https://learn.microsoft.com/en-us/azure/foundry/concepts/billing-concepts)
- Microsoft Foundry monitoring uses Azure Monitor metrics and logs to track deployment availability, performance, and usage; Azure Cost Management reports post-consumption model costs, with an approximately five-hour delay after the billing event. [[11]](https://learn.microsoft.com/en-us/AZURE/foundry/foundry-models/how-to/monitor-models)

## Conclusion

- The documented choices include managed endpoints and container-based services, and their trade-offs include GPU availability, autoscaling behavior, and possible cold starts. [[1]](https://docs.aws.amazon.com/sagemaker/latest/dg/serverless-endpoints.html) [[2]](https://learn.microsoft.com/en-us/azure/machine-learning/concept-endpoints-online) [[3]](https://docs.cloud.google.com/run/docs/configuring/services/gpu) [[4]](https://learn.microsoft.com/azure/container-apps/gpu-serverless-overview) [[5]](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-work.html) [[6]](https://learn.microsoft.com/en-us/azure/azure-functions/functions-container-apps-hosting)
- AWS, Microsoft, and Google Cloud document distinct enterprise controls, while Microsoft Foundry's documented billing models and monitoring provide specific cost-management details. [[7]](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture-generative-ai/model-inference.html) [[8]](https://learn.microsoft.com/en-us/azure/ai-services/multi-service-resource) [[9]](https://docs.cloud.google.com/gemini/platform/machine-learning/security-controls) [[10]](https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html) [[11]](https://learn.microsoft.com/en-us/AZURE/foundry/foundry-models/how-to/monitor-models) [[12]](https://learn.microsoft.com/en-us/azure/foundry/concepts/billing-concepts)

## Limits of this report

- This topic could not be researched because the search failed: Managed AI services and model options
- Not found or incomplete: The managed AI services and foundation-model options across AWS, Azure, and Google Cloud were not established because the research task failed when the web search tool was unavailable.
- Not found or incomplete: The findings do not establish cross-cloud model availability, customization or fine-tuning options, or deployment interfaces.
- Not found or incomplete: The findings do not establish support across the platforms for retrieval, agents, or common AI development tools.
- Not found or incomplete: Google Cloud or Vertex AI model inference pricing details were not established.
- Not found or incomplete: A complete cross-cloud breakdown of compute, storage, and managed-service rates was not established.
- Not found or incomplete: Specific enterprise support-plan terms for deployed AI applications were not established.

## References

1. [Deploy models with Amazon SageMaker Serverless Inference](https://docs.aws.amazon.com/sagemaker/latest/dg/serverless-endpoints.html)
2. [Online endpoints for real-time inference](https://learn.microsoft.com/en-us/azure/machine-learning/concept-endpoints-online)
3. [Configure GPU for Cloud Run services](https://docs.cloud.google.com/run/docs/configuring/services/gpu)
4. [Using serverless GPUs in Azure Container Apps](https://learn.microsoft.com/azure/container-apps/gpu-serverless-overview)
5. [Resources created by Amazon ECS Express Mode services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-work.html)
6. [Azure Container Apps hosting of Azure Functions](https://learn.microsoft.com/en-us/azure/azure-functions/functions-container-apps-hosting)
7. [Model Inference - AWS Prescriptive Guidance](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture-generative-ai/model-inference.html)
8. [Create a Foundry resource](https://learn.microsoft.com/en-us/azure/ai-services/multi-service-resource)
9. [Security controls for machine learning services](https://docs.cloud.google.com/gemini/platform/machine-learning/security-controls)
10. [Monitor model invocation using CloudWatch Logs and Amazon S3](https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html)
11. [Monitor Model Deployments in Microsoft Foundry Models](https://learn.microsoft.com/en-us/AZURE/foundry/foundry-models/how-to/monitor-models)
12. [Billing concepts for Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/billing-concepts)
