Status: preview

Subject: تقرير: كيف تغيّر وكلاء الذكاء الاصطناعي تطوير البرمجيات؟

يعرض التقرير كيف يؤتمت وكلاء الذكاء الاصطناعي بعض مهام البرمجة والاختبار والمراجعة، وكيف يدفعون المطورين إلى التركيز أكثر على تحديد المتطلبات وتنسيق العمل والتحقق من المخرجات. وتشير الأدلة إلى أن مكاسب الإنتاجية متفاوتة، وأن زيادة حجم العمل لا تضمن تحسن جودة الشيفرة أو أمنها. لذلك تظل المراجعة البشرية والضوابط الأمنية ضرورية، ولا سيما عند منح الوكلاء صلاحيات أو تنفيذ إجراءات عالية الأثر. كما تختلف الدراسات بشأن أثر اعتماد هذه الأدوات على التوظيف، ولا تحسم الأدلة المتاحة أثرها طويل الأجل.

---

# كيف تغيّر وكلاء الذكاء الاصطناعي تطوير البرمجيات؟

**الملخص:** ينقل وكلاء الذكاء الاصطناعي بعض أعمال البرمجة والاختبار والمراجعة إلى سير عمل أكثر اعتمادًا على الأتمتة والتنسيق، لكن المراجعة والحكم البشريين يظلان أساسيين. تختلف مكاسب الإنتاجية والجودة باختلاف المهمة والسياق، فيما تبرز مخاطر أمنية وتظهر نتائج متباينة بشأن التوظيف.

## المقدمة

يسأل التقرير كيف يغيّر وكلاء الذكاء الاصطناعي تطوير البرمجيات. ويعرض أثرهم في سير العمل والإنتاجية وجودة الشيفرة والأمن، ثم يتناول تغير أدوار المطورين والنتائج المتباينة بشأن التوظيف.

## النتائج الرئيسية

### تغيّر سير العمل ودور المراجعة البشرية

- يُستخدم الوكلاء في مهام مثل إعادة الهيكلة والتوثيق والاختبار ومراجعة الشيفرة، ويمكن توزيع بعض الأعمال القابلة للتكرار على عدة وكلاء بالتوازي. [[14]](https://arxiv.org/abs/2509.14745) [[15]](https://arxiv.org/abs/2601.01129) [[16]](https://blog.github.com/ai-and-ml/github-copilot/how-we-accelerated-secret-protection-engineering-with-copilot/)
- لا تلغي أتمتة هذه المهام دور البشر؛ فكثير من طلبات الدمج المولّدة احتاجت تعديلات بشرية، وظلت المراجعة البشرية حاضرة قبل اعتماد الشيفرة. [[14]](https://arxiv.org/abs/2509.14745) [[16]](https://blog.github.com/ai-and-ml/github-copilot/how-we-accelerated-secret-protection-engineering-with-copilot/)
- في دراسة طولية، ارتبط تبنّي الوكلاء بزيادة طول أوصاف طلبات الدمج وتحسن أصغر في مقاييس الاختبار، مع بقاء جهد البرمجة مستقرًا؛ ولم تثبت الدراسة أن تغيّر سلوك المراجعة سببه الوكلاء. [[9]](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.67)
- في تقييم إنتاجي لدى Atlassian، ارتبط استخدام وكيل مراجعة الشيفرة بتقليص وسيط دورة طلب الدمج وخفض التعليقات المكتوبة بشريًا، مع استمرار دور الحكم البشري. [[15]](https://arxiv.org/abs/2601.01129)

### إنتاجية متفاوتة وجودة تحتاج إلى تحقق

- قد يرفع الوكلاء حجم الإنتاج أو يسرّعوا بعض مراحل التطوير، لكن المكاسب تختلف بحسب السياق والمقياس؛ فقد ارتبط التبنّي بزيادة تراكمية في commits، بينما وجدت تجربة مضبوطة على مطورين متمرسين زيادة في وقت الإنجاز. [[5]](https://doi.org/10.3386/w35275) [[6]](https://arxiv.org/abs/2507.09089) [[8]](https://arxiv.org/abs/2511.04427)
- في بعض المهام، ساعد الوكيل المشاركين على إنجاز أعمال لم تكن أدواتهم السابقة تمكّنهم منها وخفّض الجهد المطلوب، لكن ذلك لا يثبت مكسبًا عامًا في سرعة فرق الإنتاج. [[7]](https://arxiv.org/abs/2507.08149)
- لا تضمن زيادة الإنتاجية تحسن جودة الشيفرة؛ فقد ارتبط استخدام Cursor بزيادة مستمرة في تحذيرات التحليل الساكن وتعقيد الشيفرة. [[8]](https://arxiv.org/abs/2511.04427)
- تُظهر نتائج الأمان أن عمل الشيفرة وظيفيًا لا يكفي لإثبات خلوها من الثغرات، كما أن زيادة نشاط الاختبار لا تثبت وحدها أن الاختبارات اكتشفت أخطاء أكثر. [[2]](https://arxiv.org/abs/2509.22097) [[9]](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.67)

### المخاطر الأمنية والضوابط

- رصدت الدراسات إجراءات غير آمنة في مسارات عمل وكلاء البرمجة، كما أظهرت حالات أدخل فيها الكود ثغرات رغم عمله وظيفيًا. [[1]](https://arxiv.org/abs/2507.09329) [[2]](https://arxiv.org/abs/2509.22097)
- في تجارب استغلال أمنية، استُخدمت مشكلات في وكلاء برمجة لإثبات تنفيذ أوامر اعتباطية واستخراج بيانات على نطاق واسع من دون تفاعل أو موافقة المستخدم. [[3]](https://arxiv.org/abs/2509.24240)
- توصي إرشادات OWASP بحصر أدوات الوكيل وصلاحياته في الحد اللازم، وفرض تحقق وصلاحيات في الأنظمة اللاحقة، وطلب موافقة بشرية للإجراءات عالية الأثر، مع التسجيل والمراقبة. [[4]](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/)

### تحول الأدوار ونتائج التوظيف

- يتحول جزء من عمل المطورين نحو تحديد المطلوب وضبط الوكيل ومراجعة الشيفرة المولّدة ودمجها، ما يبقي الخبرة والحكم الهندسي مهمين. [[10]](https://www.lindseyrraymond.com/assets/LaborDemand_6Nov2026.pdf) [[12]](https://arxiv.org/abs/2512.14012)
- يعرض تحليل McKinsey مثالًا على إعادة تنظيم فرق المنتجات وإسناد مهام بينية إلى الوكلاء، مع تأكيد أن إدخال الأدوات وحده لم يكن كافيًا وأن تغيير الأدوار وأساليب العمل جزء من التحول. [[13]](https://www.mckinsey.com/industries/technology-media-and-telecommunications/our-insights/beyond-the-copilot-scaling-the-agentic-product-development-life-cycle)
- تختلف نتائج الدراسات بشأن التوظيف: ارتبط اعتماد Copilot في إحدى الدراسات بانخفاض التوظيف التقني الفصلي، ولا سيما في الوظائف المبتدئة كثيفة البرمجة، بينما ارتبط في دراسة أخرى بزيادة احتمال توظيف مهندسي البرمجيات مدفوعة بالتعيينات المبتدئة. [[10]](https://www.lindseyrraymond.com/assets/LaborDemand_6Nov2026.pdf) [[11]](https://onlinelibrary.wiley.com/doi/10.1111/coep.70035)
- تُظهر دراسة انخفاض التوظيف استقرارًا إجمالًا في توظيف المهندسين ذوي الخبرة، مع ارتفاع متطلبات الخبرة وبعض المؤهلات لبعض الوظائف. [[10]](https://www.lindseyrraymond.com/assets/LaborDemand_6Nov2026.pdf)

## الخاتمة

- تغيّر الوكلاء تطوير البرمجيات بأتمتة أجزاء من العمل وتسريع بعض المهام، وبزيادة الحاجة إلى تحديد المتطلبات وتنسيق العمل ومراجعة المخرجات؛ لكن الإنتاجية لا ترتفع في كل سياق، وتظل جودة الشيفرة وأمنها بحاجة إلى تحقق وضوابط بشرية. [[5]](https://doi.org/10.3386/w35275) [[6]](https://arxiv.org/abs/2507.09089) [[8]](https://arxiv.org/abs/2511.04427) [[9]](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.67) [[12]](https://arxiv.org/abs/2512.14012) [[14]](https://arxiv.org/abs/2509.14745) [[16]](https://blog.github.com/ai-and-ml/github-copilot/how-we-accelerated-secret-protection-engineering-with-copilot/)
- لا تتفق الأدلة على اتجاه أثر اعتماد الأدوات في التوظيف: رصدت دراسة انخفاضًا في بعض فئات التوظيف التقني، بينما رصدت أخرى زيادة في احتمال توظيف مهندسي البرمجيات. [[10]](https://www.lindseyrraymond.com/assets/LaborDemand_6Nov2026.pdf) [[11]](https://onlinelibrary.wiley.com/doi/10.1111/coep.70035)

## حدود هذا التقرير

- تعارض بين المصادر: تختلف الدراسات بشأن اتجاه التوظيف بعد اعتماد أدوات الذكاء الاصطناعي: إحداها ترصد انخفاضًا في التوظيف التقني، وأخرى ترصد زيادة في احتمال توظيف مهندسي البرمجيات، مع اختلاف العينات والمنهج والسياق.
- معلومات غير موجودة أو غير مكتملة: لا تحسم الأدلة المتاحة الأثر طويل الأجل للوكلاء على إجمالي وظائف المطورين أو المسارات المهنية.
- معلومات غير موجودة أو غير مكتملة: لا تقيس مؤشرات الجودة البنيوية المذكورة مباشرةً معدل العيوب الفعلية أو الأخطاء التي تصل إلى المستخدمين.
- معلومات غير موجودة أو غير مكتملة: لا تثبت زيادة نشاط الاختبار وحدها أن الاختبارات اكتشفت أخطاء أكثر.
- معلومات غير موجودة أو غير مكتملة: لا تسمح نتائج بعض الدراسات، بسبب صغر العينات أو اختلاف المهام والأدوات أو اعتماد التصاميم الرصدية، بتعميم مكاسب السرعة على فرق الإنتاج عمومًا.

## المراجع

1. [When Developer Aid Becomes Security Debt: A Systematic Analysis of Insecure Behaviors in LLM Coding Agents](https://arxiv.org/abs/2507.09329)
2. [SecureAgentBench: Benchmarking Secure Code Generation under Realistic Vulnerability Scenarios](https://arxiv.org/abs/2509.22097)
3. [Takedown: How It’s Done in Modern Coding Agent Exploits](https://arxiv.org/abs/2509.24240)
4. [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/)
5. [Writing Code vs. Shipping Code: Productivity Effects Across Generations of AI Coding Tools](https://doi.org/10.3386/w35275)
6. [Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity](https://arxiv.org/abs/2507.09089)
7. [Code with Me or for Me? How Increasing AI Automation Transforms Developer Workflows](https://arxiv.org/abs/2507.08149)
8. [Speed at the Cost of Quality? The Impact of LLM Agent Assistance on Software Development](https://arxiv.org/abs/2511.04427)
9. [Does Working with AI Agents Change How Developers Code, Test, and Review?](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.67)
10. [AI-Assisted Programming and Labor Demand](https://www.lindseyrraymond.com/assets/LaborDemand_6Nov2026.pdf)
11. [Firms' GitHub Copilot adoption and labor market outcomes for software engineers](https://onlinelibrary.wiley.com/doi/10.1111/coep.70035)
12. [Professional Software Developers Don't Vibe, They Control: AI Agent Use for Coding in 2025](https://arxiv.org/abs/2512.14012)
13. [Rethinking agentic product development](https://www.mckinsey.com/industries/technology-media-and-telecommunications/our-insights/beyond-the-copilot-scaling-the-agentic-product-development-life-cycle)
14. [On the Use of Agentic Coding: An Empirical Study of Pull Requests on GitHub](https://arxiv.org/abs/2509.14745)
15. [RovoDev Code Reviewer: A Large-Scale Online Evaluation of LLM-based Code Review Automation at Atlassian](https://arxiv.org/abs/2601.01129)
16. [How we accelerated Secret Protection engineering with Copilot](https://blog.github.com/ai-and-ml/github-copilot/how-we-accelerated-secret-protection-engineering-with-copilot/)
