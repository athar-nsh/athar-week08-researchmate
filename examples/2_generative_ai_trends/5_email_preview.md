Status: preview

Subject: Latest Trends in Generative AI: Key Findings and Caveats

This report surveys recent developments in generative AI, including open-weight models, multimodal generation, and the expansion of agentic applications. It highlights growing enterprise adoption and infrastructure changes, while emphasizing that scaling and realized returns remain uneven and many agent deployments still rely on bounded tasks and human oversight. It also reviews governance efforts around transparency, evaluation, safety, copyright, content provenance, and privacy. The findings have important limits: the cited adoption measures are not directly comparable, and the evidence does not establish broad agent deployment or consistent effectiveness of governance in practice.

---

# Latest Trends in Generative AI

**Summary:** Generative AI is advancing through open-weight models, multimodal generation, and increasingly agentic applications, while organizations expand adoption and adjust infrastructure. Deployment remains uneven: agents often require human oversight, enterprise returns and scaling vary, and governance efforts are addressing transparency, safety, evaluation, copyright, provenance, and privacy.

## Introduction

This report examines recent trends in generative AI across model capabilities, agents and applications, enterprise adoption and infrastructure, and governance and risks, based on the supplied findings.

## Main findings

### Models and capabilities

- Open-weight releases have become more prominent, including reasoning models whose weights can be customized and a reasoning approach trained with reinforcement-learning stages. [[11]](https://help.openai.com/en/articles/9624314-model-release-notes)
- Video generation is moving toward coordinated multimodal input and output, including systems that combine text, images, video, and audio and generate video with integrated stereo audio. [[12]](https://www.minimax.io/news/minimax-h3-open-source)
- Research on synchronized audio-video generation is using separate video and audio streams joined through cross-attention, with code and checkpoints released under an open license. [[13]](https://arxiv.org/abs/2610.05608)

### Agents and applications

- Agent use is extending toward more end-to-end work, while production deployments commonly remain bounded and rely on human intervention or evaluation. [[1]](https://arxiv.org/abs/2512.04123) [[3]](https://www.anthropic.com/research/claude-code-expertise?medium=mob)
- In a 2026 professional survey, respondents most often reported agents in customer service, followed by research and data analysis. [[2]](https://www.langchain.com/2026-state-of-agent-engineering)
- A customer-support provider reported substantial early-access use of custom agents and improvements in automated resolutions and human handle times for participating customers. [[4]](https://claude.com/customers/zendesk)
- The available agent findings measure different things, including deployment characteristics, survey responses, observed coding sessions, and one early-access customer example. [[1]](https://arxiv.org/abs/2512.04123) [[2]](https://www.langchain.com/2026-state-of-agent-engineering) [[3]](https://www.anthropic.com/research/claude-code-expertise?medium=mob) [[4]](https://claude.com/customers/zendesk)

### Adoption and infrastructure

- Survey findings show rising enterprise AI adoption and spending, but also uneven organizational scaling and realized returns. [[5]](https://camo.hku.hk/ai-adoption-survey-2026/index.html) [[6]](https://www.capgemini.com/us-en/insights/research-library/generative-ai-in-organizations-2025/) [[9]](https://menlovc.com/perspective/2026-the-state-of-enterprise-ai/)
- Reported adoption measures are not directly comparable because the surveys cover different populations, years, and measures of use, scaling, and spending. [[5]](https://camo.hku.hk/ai-adoption-survey-2026/index.html) [[6]](https://www.capgemini.com/us-en/insights/research-library/generative-ai-in-organizations-2025/) [[9]](https://menlovc.com/perspective/2026-the-state-of-enterprise-ai/)
- A study of local AI inference found substantial gains in its measures of intelligence per watt and the share of queries local models could handle between 2023 and 2025. [[7]](https://arxiv.org/abs/2511.07885)
- Organizations are adapting where and how AI workloads run, with data-center operators reporting power and cooling upgrades and enterprises reporting workload moves in response to rising costs. [[8]](https://nextdc.com/hubfs/Uptime%20Institute%20AI%20Infrastructure%20Survey%202025.pdf#page=1) [[10]](https://www.cloudera.com/blog/business/the-state-of-enterprise-ai--what-it-really-takes-to-scale-enterprise-ai.html)

### Governance and risks

- Transparency rules under the EU AI Act began applying in August 2026, including disclosure and machine-readable marking obligations for certain AI-generated or manipulated content. [[14]](https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations)
- AI governance efforts address risks such as cybersecurity threats, harmful manipulation, copyright use in training, and privacy concerns involving personal data. [[15]](https://digital-strategy.ec.europa.eu/en/policies/enforcement-ai-act) [[16]](https://www.gov.uk/government/publications/report-and-impact-assessment-on-copyright-and-artificial-intelligence/report-on-copyright-and-artificial-intelligence) [[19]](https://www.oecd.org/en/publications/enhancing-user-control-and-privacy-protections-in-the-context-of-ai_e0bd9a46-en/full-report.html)
- Evaluation frameworks are being developed to assess AI systems, including multimodal and agentic systems, against real-world impacts and outcomes. [[17]](https://www.nist.gov/artificial-intelligence/ai-research/tevv-athlon-framework-evaluating-ai-systems)
- Content provenance metadata can record information about media origins and edits, but it cannot by itself establish whether content is true. [[18]](https://media.defense.gov/2025/Jan/29/2003634788/-1/-1/0/CSI-CONTENT-CREDENTIALS.PDF)

## Conclusion

- The latest trends point to more open-weight releases, broader multimodal generation, and expanding agent use alongside growing enterprise adoption and infrastructure adaptation. [[1]](https://arxiv.org/abs/2512.04123) [[3]](https://www.anthropic.com/research/claude-code-expertise?medium=mob) [[5]](https://camo.hku.hk/ai-adoption-survey-2026/index.html) [[6]](https://www.capgemini.com/us-en/insights/research-library/generative-ai-in-organizations-2025/) [[7]](https://arxiv.org/abs/2511.07885) [[8]](https://nextdc.com/hubfs/Uptime%20Institute%20AI%20Infrastructure%20Survey%202025.pdf#page=1) [[9]](https://menlovc.com/perspective/2026-the-state-of-enterprise-ai/) [[10]](https://www.cloudera.com/blog/business/the-state-of-enterprise-ai--what-it-really-takes-to-scale-enterprise-ai.html) [[11]](https://help.openai.com/en/articles/9624314-model-release-notes) [[12]](https://www.minimax.io/news/minimax-h3-open-source) [[13]](https://arxiv.org/abs/2610.05608)
- The pace of adoption does not yet imply uniform scaling or returns, and many agent deployments continue to depend on bounded tasks and human oversight. [[1]](https://arxiv.org/abs/2512.04123) [[5]](https://camo.hku.hk/ai-adoption-survey-2026/index.html) [[6]](https://www.capgemini.com/us-en/insights/research-library/generative-ai-in-organizations-2025/) [[9]](https://menlovc.com/perspective/2026-the-state-of-enterprise-ai/)
- Governance is advancing through transparency rules and evaluation work, while the evidence also highlights continuing security, copyright, provenance, and privacy concerns. [[14]](https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations) [[15]](https://digital-strategy.ec.europa.eu/en/policies/enforcement-ai-act) [[16]](https://www.gov.uk/government/publications/report-and-impact-assessment-on-copyright-and-artificial-intelligence/report-on-copyright-and-artificial-intelligence) [[17]](https://www.nist.gov/artificial-intelligence/ai-research/tevv-athlon-framework-evaluating-ai-systems) [[18]](https://media.defense.gov/2025/Jan/29/2003634788/-1/-1/0/CSI-CONTENT-CREDENTIALS.PDF) [[19]](https://www.oecd.org/en/publications/enhancing-user-control-and-privacy-protections-in-the-context-of-ai_e0bd9a46-en/full-report.html)

## Limits of this report

- Not found or incomplete: The findings do not provide a common, comparable measure of enterprise adoption or spending across surveys, so they do not establish a single overall rate of adoption or scaling.
- Not found or incomplete: The evidence for agent use does not establish that observed coding-session changes represent enterprise-wide production deployment, and the customer-support example is explicitly an early-access case rather than evidence of broad scaling.
- Not found or incomplete: The model findings do not provide comparative benchmarks for capability, reliability, cost, or real-world performance across the described releases and architectures.
- Not found or incomplete: The findings describe governance requirements and risk areas but provide limited evidence about how consistently organizations comply with them or how effective the measures are in practice.

## References

1. [Measuring Agents in Production](https://arxiv.org/abs/2512.04123)
2. [State of AI Agents](https://www.langchain.com/2026-state-of-agent-engineering)
3. [How Claude Code is used in practice](https://www.anthropic.com/research/claude-code-expertise?medium=mob)
4. [Zendesk Claude and AWS case study](https://claude.com/customers/zendesk)
5. [AI Adoption in Enterprise 2026: A View from the Top](https://camo.hku.hk/ai-adoption-survey-2026/index.html)
6. [Generative AI Report 2025](https://www.capgemini.com/us-en/insights/research-library/generative-ai-in-organizations-2025/)
7. [Intelligence per Watt: Measuring Intelligence Efficiency of Local AI](https://arxiv.org/abs/2511.07885)
8. [Uptime Institute AI Infrastructure Survey 2025](https://nextdc.com/hubfs/Uptime%20Institute%20AI%20Infrastructure%20Survey%202025.pdf#page=1)
9. [2026: The State of Enterprise AI](https://menlovc.com/perspective/2026-the-state-of-enterprise-ai/)
10. [The State of Enterprise AI: What It Really Takes to Scale Enterprise AI](https://www.cloudera.com/blog/business/the-state-of-enterprise-ai--what-it-really-takes-to-scale-enterprise-ai.html)
11. [Model Release Notes](https://help.openai.com/en/articles/9624314-model-release-notes)
12. [Open General Intelligence: MiniMax H3 Is Now Open Source](https://www.minimax.io/news/minimax-h3-open-source)
13. [Kandinsky 6.0 Video: Foundation Models for Synchronized Video and Audio Generation](https://arxiv.org/abs/2610.05608)
14. [Guidelines on transparency obligations for providers and deployers of certain AI systems](https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations)
15. [The enforcement framework of the AI Act](https://digital-strategy.ec.europa.eu/en/policies/enforcement-ai-act)
16. [Report on Copyright and Artificial Intelligence](https://www.gov.uk/government/publications/report-and-impact-assessment-on-copyright-and-artificial-intelligence/report-on-copyright-and-artificial-intelligence)
17. [The TEVV-Athlon Framework for Evaluating AI Systems](https://www.nist.gov/artificial-intelligence/ai-research/tevv-athlon-framework-evaluating-ai-systems)
18. [Content Credentials: Strengthening Multimedia Integrity in the Generative AI Era](https://media.defense.gov/2025/Jan/29/2003634788/-1/-1/0/CSI-CONTENT-CREDENTIALS.PDF)
19. [Enhancing user control and privacy protections in the context of AI](https://www.oecd.org/en/publications/enhancing-user-control-and-privacy-protections-in-the-context-of-ai_e0bd9a46-en/full-report.html)
