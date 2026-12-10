# The Unified Control Framework (UCF): Establishing a Common Foundation for Enterprise AI Governance, Risk Management and Regulatory Compliance

> **Provenance:** Faithful extraction from source PDF `docs/sources/unified-ai-control.pdf` — "The Unified Control Framework" (UCF), arXiv:2503.05937v1 [cs.CY], 7 Mar 2025 (dated March 11, 2025). Authors: Ian W. Eisenberg¹, Lucía Gamboa¹, Eli Sherman¹ (¹Credo AI). This document reproduces the full substantive content of the 31-page source (main text, figures/tables as Markdown, and both appendices) for RAG/search purposes. No commentary, analysis, or content beyond the source has been added. Where the source itself contains an inconsistency, typo, or truncated passage, it is reproduced as-is and flagged explicitly rather than corrected or completed.

---

## Abstract

The rapid adoption of AI systems presents enterprises with a dual challenge: accelerating innovation while ensuring responsible governance. Current AI governance approaches suffer from fragmentation, with risk management frameworks that focus on isolated domains, regulations that vary across jurisdictions despite conceptual alignment, and high-level standards lacking concrete implementation guidance. This fragmentation increases governance costs and creates a false dichotomy between innovation and responsibility. We propose the Unified Control Framework (UCF): a comprehensive governance approach that integrates risk management and regulatory compliance through a unified set of controls. The UCF consists of three key components: (1) a comprehensive risk taxonomy synthesizing organizational and societal risks, (2) structured policy requirements derived from regulations, and (3) a parsimonious set of 42 controls that simultaneously address multiple risk scenarios and compliance requirements. We validate the UCF by mapping it to the Colorado AI Act, demonstrating how our approach enables efficient, adaptable governance that scales across regulations while providing concrete implementation guidance. The UCF reduces duplication of effort, ensures comprehensive coverage, and provides a foundation for automation, enabling organizations to achieve responsible AI governance without sacrificing innovation speed.

---

## 1. Introduction

The widespread adoption of artificial intelligence (AI) systems (Accenture, 2022), accelerated by advances in large language models and generative AI (Perrault and Clark, 2024), has created an urgent need for effective enterprise AI governance (Pispa and Halunen, 2024). Organizations face mounting pressure to leverage AI capabilities to keep up with disruptive competition, while ensuring their systems are developed and deployed responsibly. This challenge is particularly acute as AI systems developed by enterprises increasingly influence critical decisions affecting individuals' access to resources, opportunities, and services fundamental to human flourishing (Selbst et al., 2019; Barocas and Selbst, 2016). However, implementing effective AI governance in practice remains difficult due to several key challenges.

First, existing risk management frameworks for AI systems present a fragmented landscape. While valuable work has been done in identifying potential harms and risks of AI systems (Slattery et al., 2024; AI, 2023; Sherman and Eisenberg, 2024; ATLAS, 2024), current frameworks often focus on specific domains (e.g., technical ML risks, societal impacts) without providing comprehensive coverage of enterprise concerns. This creates both coverage gaps and redundancies in risk management efforts when organizations attempt to implement multiple frameworks simultaneously. Moreover, these frameworks typically lack concrete operational guidance, leaving organizations to translate abstract principles into actionable processes.

Second, the emerging regulatory landscape for AI governance presents a complex patchwork of requirements across jurisdictions. Recent legislation across the globe, such as the EU AI Act (European Union, 2024), Colorado SB 24-205 (Assembly, 2024), and the South Korean AI Basics Act (of the Republic of Korea, 2024), imposes various obligations on organizations developing or deploying AI systems. While these regulations tend to address similar underlying concerns, they differ in their specific requirements and terminology. This regulatory fragmentation increases compliance costs and complexity for organizations operating across multiple jurisdictions.

Third, the dual mandate of enterprise AI governance – to both enable responsible innovation and ensure appropriate controls – creates tension between competing objectives. Organizations must balance the pressure to rapidly adopt AI capabilities against the need to implement appropriate safeguards. This challenge is exacerbated by the lack of standardized best practices for AI governance and the difficulty of measuring governance effectiveness.

### Standards: a partial salvo

One fast-evolving space pertinent to these challenges is the creation of ecosystem-wide standards, frameworks, or codes of practice. For instance, the International Standards Organization and International Electrotechnical Commission (ISO/IEC) 42001 AI Management Standard (Organization, 2023) and the National Institute for Standards and Technology (NIST)'s AI Risk Management Framework (AI, 2023) provide preliminary methodologies for AI governance. While these initiatives provide a solid starting point to advance interoperable and adaptable frameworks, they focus on processes at the organization level and remain too high-level for contextual risk management of use cases. The resulting guidance is therefore non-comprehensive, quickly outdated, hard to operationalize, and difficult to reconcile with other AI governance practices an organization may adopt (e.g., adherence to multiple standards, frameworks or regulations).

Given the nascency of these standards, most organizations end up developing their own internal governance practices, combining elements from multiple frameworks with organization-specific requirements. While satisfying immediate goals, this approach lacks long-term vision and requires substantial effort when the approach needs to be updated in response to changing risks or technological advances, or adapted for use by another team. Ultimately, many standards, regulations, and internal efforts share common goals and involve overlapping actions, but the rapid development of different approaches and vocabulary in the AI space has created unneeded complexity that slows adaptation and increases the cost of governance.

### Contributions

In this paper, we propose a Unified Control Framework (UCF) that addresses these challenges by providing a comprehensive and efficient approach to enterprise AI governance. The UCF consists of three key components:

- A synthesized risk taxonomy that covers both organizational and societal risks
- A library of "policy requirements" which organize regulatory and standards derived goals, and
- A parsimonious set of controls that simultaneously address multiple risk scenarios and policy requirements coupled with implementation guidance that bridges the gap between abstract requirements and concrete actions.

These components will help reduce the cost and complexity of governance while improving its quality and breadth, empowering organizations to implement meaningful oversight mechanisms that protect individual rights, promote fairness and accountability, and ensure transparency in how AI systems affect people's lives. Similar approaches have been adopted in other domains, including data privacy & cyber security (Pattakou et al., 2024), and general enterprise compliance (Unified Compliance, [n. d.]), but never applied explicitly to synthesizing risk mitigation and compliance activities, or to the AI domain.

The remainder of this paper is organized as follows: Section 2 describes the UCF conceptually. Section 3 details our methodology for developing the UCF. Section 4 presents the framework architecture and components and initial validation through regulatory mapping and industry implementation case studies. Finally, Section 5 concludes with a discussion of benefits and limitations, implications for AI governance practice, and future research.

---

## 2. The Unified Control Framework: A Conceptual Overview

Effective AI governance requires addressing three separate concerns: risk management, regulatory compliance, and practical implementation. The Unified Control Framework (UCF) meets this need by connecting three components (Figure 1): a risk taxonomy, a policy requirement library, and a unified control library. By mapping between these components, enterprises can select a set of controls that efficiently mitigate relevant risks and meet their compliance requirements.

**Figure 1 (caption):** The unified control framework establishes bidirectional mappings between policy requirements, risk scenarios, and controls. (Left) The policy requirements Library contains structured requirements derived from regulations and organizational policies, while the risk taxonomy organizes scenarios into hierarchical categories (e.g., Malicious Use, Privacy). (Right) The unified control library houses implementable controls with detailed specifications, each potentially satisfying multiple policy requirements and mitigating multiple risks. (Center) The governance context determines how these controls should be configured based on the specific combination of applicable regulations and identified risks.

### Table 1: Risk Types and Scenario Counts

> Note: this table is reproduced exactly as printed in the source. See the "Discrepancy note" immediately below — the per-type counts as printed sum to 51, not the stated Total of 50, and the appendix (Section A below) enumerates only 3 scenarios under "Performance & Robustness," not 4.

| Risk Type | Number of Scenarios |
|---|---|
| AI Agency | 3 |
| Environmental Harm | 1 |
| Explainability & Transparency | 5 |
| Fairness & Bias | 3 |
| Harmful Content | 3 |
| Human-AI Interaction | 5 |
| Information Integrity | 2 |
| Legal | 3 |
| Malicious Use | 4 |
| Operational | 3 |
| Performance & Robustness | 4 |
| Privacy | 2 |
| Security | 5 |
| Societal Impact | 5 |
| Third Party | 3 |
| **Total** | **50** |

> **Discrepancy note (not in source, added only to flag an internal inconsistency for faithful-extraction purposes):** Summing the per-row counts as printed above yields 51, not 50. The detailed Appendix A risk-scenario table (Section "Appendix A: Risk Taxonomy" below) was visually cross-checked against the PDF and enumerates exactly 3 "Performance & Robustness" scenarios ("Lack of adequate capabilities," "Oversight and evaluation challenges," "Lack of robustness"), which is consistent with the stated Total of 50, not the "4" printed in this table's "Performance & Robustness" row. This inconsistency exists in the source document itself; no scenario has been fabricated or omitted in this extraction.

### 2.1 Component descriptions

#### 2.1.1 Risk taxonomy

The risk taxonomy follows the MECE principle (Mutually Exclusive, Collectively Exhaustive), a systematic categorization method where items have no overlap (mutually exclusive) while covering all possibilities (collectively exhaustive). This form of risk taxonomy is easier to integrate with other processes as relatively simple processes can determine when one risk scenario applies and what governance actions should be taken as a consequence.

The risk taxonomy spans 15 risk types (Table 1), ranging from technical concerns like "Performance & Robustness" to broader issues such as 'social impact', with approximately 50 specific risk scenarios. The full list of risk scenarios without associated risk types and descriptions are included in the appendix (A). Each risk scenario describes a concrete way an AI system might cause harm or create problems for organizations or society, with an extended description covering potential consequences, affected stakeholders, contributing factors, concrete examples and supporting citations. As an example, the "Harmful Content" risk type is organized into three risk scenarios: "Toxic content", "Obscene and sexually abusive content", and "Dangerous or violent content". This granularity enables organizations to identify relevant risk pathways while maintaining a clear connection to higher-level risk types that often align with organizational functions or regulatory categories.

#### 2.1.2 Policy requirements

The policy requirement library is derived from AI-relevant regulations as they are introduced. Specifically, the policy requirements in the library are each a shallow transformation of regulatory text using simplified language, along with citations to the original text, and, most critically, the controls and control configurations (described below) which satisfy the requirement.

Policy requirements represent regulations, standards and frameworks and establish the "what" of AI governance goals without establishing "how" to achieve these goals. For example, the Colorado AI Act (Assembly, 2024) requires deployers of high-risk AI systems to complete an impact assessment but does not elaborate on how to assess potential societal impacts such as an AI system's effect on employment or economic systems.

#### 2.1.3 Control library

The operational core of the UCF is the control library. Each control represents a governance action or process and the totality of the library represents the set of practices needed to comprehensively address all AI risks and regulatory requirements. The dual-purpose nature of controls represents a key efficiency: organizations can satisfy both risk management and compliance needs through a single set of well-designed actions. Each control consists of an ID, a description, implementation guidance, a flexible configuration (described below) and mappings to associated risk scenarios and policy requirements.

To achieve the dual goals of risk management and satisfying compliance requirements, controls are specified at a relatively abstract level. Each control therefore requires a tailored set of tasks, defined based on the specific use case and governance context, which we refer to as the use case-specific 'configuration' of the control. It is the responsibility of the governor to identify the appropriate configuration, informed by the governance context (relevant risks and compliance needs) and specifics of the use case.

These tasks should be concrete and auditable, allowing the completed set of all tasks to serve as evidence that the control has been successfully implemented. An example configuration might specify that the control requires particular documentation, implementing an ML monitoring system, or that specific performance metrics be measured using a particular evaluation dataset.

In general, the tasks comprising a control's configuration will require integration between the tooling used for governance and other software systems used for model development, experimentation, metric tracking, and other components of the AI development lifecycle (e.g., MLFlow, GitHub, the organization's cloud provider). Presently, this integration is often implemented directly by humans who read requirements in the governance system, ensure they are completed (outside of the governance system), and then report evidence of those tasks back to the governance system. This process is often laborious and automating the integration between these various software systems is a powerful way for organizations to simultaneously increase efficiency and enforce policy through code.

Articulating a system to precisely construct the appropriate context-dependent configuration for each control is beyond the scope of this paper. However, we also include detailed implementation guidance for each control which bridges the gap between abstract requirements and concrete action in the generic case. This guidance gives organizations direction, including potential integration points or expected obstacles, as well as a default set of actions to accomplish the control's goals in the generic case. A simplified example of this implementation guidance is shown in Figure 2.

#### Figure 2: Example Implementation Guidance — CONTROL-001

> **Figure 2 caption:** Simplified implementation guidance for establishing AI system access controls (CONTROL-001). This example showcases a simplified version of the implementation guidance associated with each control. In realistic execution the implementation guidance contains lengthier description of the required actions, potentially including code-snippets.

**Implementation Guidance: CONTROL-001 — Establish AI System Access Controls**

*Overview:*
Success for this control means having comprehensive access controls ensuring only authorized personnel and processes interact with AI systems. This includes role-based access control (RBAC), authentication mechanisms, and detailed audit logging.

*Key Integration Points:*
- Identity and Access Management (IAM) Solutions (e.g., Okta, AWS IAM)
- Logging/Monitoring Tools (e.g., Splunk, ELK Stack)
- RBAC Implementation Libraries

*Common Pain Points:*
- Misalignment between team roles and responsibilities
- Unclear ownership of access configurations
- Inadequate permission scoping leading to over-permissive roles

*Required Actions:*
1. Define access control policies and procedures
2. Implement RBAC for all system components
3. Set up authentication mechanisms (SSO, MFA)
4. Configure audit logging for access events
5. Establish regular review cycles

*Evidence Requirements:*
- Documented access control policies
- RBAC configuration files
- Authentication setup logs
- Audit logging records
- Review documentation

*Key Stakeholders:*
- Security administrators
- IT administrators
- Compliance officers
- Development teams

### 2.2 Mapping between the components

The risk taxonomy, policy requirements, and controls synthesize and distill information relevant for AI governance, but it is the mapping between these components that makes AI governance actionable and efficient. The mapping creates a many-to-many relationship, where each control can address multiple risk scenarios and each risk scenario can be mitigated by multiple controls. The same is true for the mapping between controls and policy requirements.

Each risk scenario is mapped to one or more controls indicating that the control generally mitigates that risk scenario. The degree of mitigation is assumed to be non-negligible, but the specific degree is implementation and context dependent. This mapping is also defined without respect to a particular use case, and thus assumes that certain AI governance controls can be suggested without full knowledge of the AI use case context, which is supported by the implementation of control configurations. Essentially, the mapping we provide is a simplification made to enhance generalization, and we treat the risk scenario-to-control mapping as initial guidance for governance that can be refined at later stages by configuring controls or otherwise adapting the governance plan. The mapping is bi-directional, so once a risk scenario is mapped to control the converse is also true. Thus some controls may be relevant for multiple risk scenarios.

The goal of policy requirement mapping is to find a set of controls that ensures compliance. This mapping must be more precise than risk mapping, as regulatory compliance often demands specific actions or outcomes. We achieve this through detailed analysis of each policy requirement, identifying the minimal set of controls necessary for compliance and the necessary configuration of those controls to meet the requirements.

Each policy requirement is associated with a configuration of one or more controls sufficient to meet the requirement. As mentioned above, each control's configuration determines the set of tasks that must be completed to satisfy that control. This configuration is directly informed by the risk and compliance context necessitating this control in the first place. Each risk scenario and policy requirement may demand specific control instantiations. **For example, NYC Local Law 144 is a regulation mapped to the control "Establish and apply fairness testing and validation framework" [CONTROL-014].** However, NYC Local Law 144 is more prescriptive and requires that some form of disparate impact is calculated, which would materialize as a set of tasks in the control's configuration.

To summarize, each control is mapped to potentially multiple risk scenarios and policy requirements, with each mapping specifying (where applicable) necessary tasks that must be completed, which partially compose the control's configuration. Beyond these necessary conditions, the organization themselves may demand additional tasks be completed depending on the use case context, which would lead to further customization of the control Configuration. Thus, when an organization identifies risks and compliance requirements they are concerned with, the UCF's mappings imply a clear set of controls, which can serve as the governance plan for that use case.

### 2.3 Example application: training data documentation requirements

Consider how existing regulations that require AI system training data disclosure flow through the framework:

- **The EU AI Act** requires providers of high-risk AI systems to draw up technical documentation which is translated into a specific policy requirement.
- Policy requirements map to one or more controls. For this example, the EU AI Act requirement maps to **"Establish AI system documentation framework" [CONTROL-009]**.
- Implementation guidance associated with the control directs the organization on how to successfully execute the control.
- (Outside of the framework) External compliance mechanisms evaluate whether compliance has, in fact, been achieved.

Beyond compliance with this single regulation, the mapping between controls and other policy requirements and risks supports other governance needs. For example, the same control [CONTROL-009] can simultaneously mitigate multiple risk scenarios, including **'Opaque system architecture'** and **'Over- or underreliance and unsafe use'**. The control also applies to other AI regulations: **the Colorado AI Act and frameworks like ISO/IEC 42001** all have policy requirements necessitating documentation and disclosure, which this control supports.

This unified approach reduces duplication of effort by identifying natural synergies between risk mitigation and compliance activities. It also maintains clear traceability; organizations can demonstrate how specific controls address both risks and regulatory requirements. Furthermore, it scales efficiently as new risks or regulations emerge, since covering these gaps is achieved by following our mapping methodology. Finally, it provides a foundation for future automation and technical integration through its standardized control library.

The following sections detail our methodology for developing each component of this framework and validating its effectiveness.

> **Note on regulation ↔ control mappings explicitly named in the source narrative (Sections 2.2–2.3), outside of the formal Colorado AI Act validation table in Appendix A.2:**
> - EU AI Act (technical documentation requirement) → CONTROL-009 ("Establish AI system documentation framework")
> - Colorado AI Act (documentation/disclosure-related requirements) → CONTROL-009 (general statement; see Appendix A.2 below for the full, formal Colorado AI Act requirement-to-control mapping)
> - ISO/IEC 42001 (documentation/disclosure-related requirements) → CONTROL-009 (general statement; no formal item-by-item mapping table for ISO/IEC 42001 is provided in the source)
> - NYC Local Law 144 (disparate impact testing requirement) → CONTROL-014 ("Establish and apply fairness testing and validation framework")
>
> The source paper does **not** include a comprehensive, line-item mapping table between EU AI Act or ISO/IEC 42001 requirements and the 42 controls (unlike the Colorado AI Act, which received a full validation mapping — see Appendix A.2). The only full regulatory-mapping table in the source document is for the Colorado AI Act.

---

## 3. Methodology: building a unified framework

To develop the UCF, our methodology comprises three primary phases: risk taxonomy development, UCF synthesis, and framework validation.

### 3.1 Risk taxonomy development

We developed the risk taxonomy by building upon three major risk frameworks: the MIT AI Risk Repository (Slattery et al., 2024), NIST's AI Risk Management Framework (AI, 2023), and IBM's AI Risk Atlas (IBM, 2024). We do not claim that this taxonomy is a meta-scientific synthesis of the field (as the AI Risk Repository claims), but rather a practical distillation.

**Figure 3 (caption):** Interactive visualization of our Unified Control Framework (UCF) revealing the interconnected nature of AI governance requirements. (a) Circles represent controls (sized by their connection count and with colored outlines reflecting related risks), pentagons indicate policy requirements, and colored squares denote different risk types (e.g., Privacy, Fairness & Bias, Human-AI Interaction). The force-directed layout dynamically positions elements based on their relationships, surfacing emergent clusters and highlighting how individual controls often serve multiple governance purposes. (b) Detailed view of one control which highlights its particular connections and provides a tooltip of the node. (c) The list of controls, risk scenarios and policy requirements are viewable in list view from panels on the side. The visualization can be directly interacted with at a companion website, which showcases a subset of the UCF's components and relationships.

The analysis process consisted of four steps:

- Identify risk type categories, extracted from existing taxonomies and expert opinion
- Risk scenario extraction from existing taxonomies
- Coverage gap identification
- Consolidation & de-duplication
- Risk taxonomy validation

*(Note: the source lists five bullet items under a heading stating "four steps"; this is reproduced exactly as printed.)*

Initial analysis revealed significant framework overlap alongside crucial gaps in coverage. While academic frameworks demonstrate strength in identifying societal-level risks (e.g., "AI-enabled discrimination" or "environmental harm"), they frequently omit enterprise-specific concerns such as third-party dependencies or operational integration challenges. Conversely, industry frameworks effectively capture a subset of enterprise risks related to security, privacy, explainability, and performance, but exhibit limited treatment of broader societal implications.

The consolidation phase used the MECE principle to ensure that our risk categories are both distinct and comprehensive, avoiding both gaps and redundancies in coverage. To support this process, we developed a novel methodology leveraging Claude's natural language processing capabilities. First, we used Claude to analyze the semantic relationships between risk descriptions, generating clusters of conceptually related risks. These clusters were then refined through expert review, with particular attention to potential gaps and overlaps. Where gaps were identified, Claude assisted in risk formulation by synthesizing concepts from existing frameworks and literature, with all generated risks undergoing expert validation. Finally, Claude evaluated risk descriptions against objective criteria including clarity, specificity, and enterprise relevance, providing quantitative scores that informed subsequent refinement. This computer-assisted approach enabled systematic analysis of a large corpus of risk descriptions while maintaining human oversight of the taxonomic structure.

Finally, we conducted structured interviews with six employees of an AI Governance-focused company representing diverse practitioners relevant for AI governance: data scientists, AI governance consultants, enterprise AI governance practitioners and policy experts. The interviews followed a semi-structured protocol focusing primarily on risk taxonomy comprehensiveness, understandability and applicability.

### 3.2 Control framework synthesis

The development of the control framework followed an iterative synthesis process aimed at creating efficient controls capable of addressing multiple risks while satisfying regulatory requirements. The process consisted of four main phases.

The first phase focused on initial control generation. We began by generating controls specific to each risk in our taxonomy, producing an initial set of over 100 controls with at least one control associated with each risk. These controls were informed by three sources: existing industry practices identified through practitioner interviews, technical controls from established AI governance frameworks, and expert assessment from the before-mentioned AI Governance company's research team.

The second phase involved control consolidation. Analysis of the initial control set revealed substantial overlap in risk mitigation strategies. We found that controls related to model documentation, testing protocols, and monitoring systems often address multiple risks simultaneously. Through iterative refinement, we consolidated the initial set to approximately 40 core controls while maintaining comprehensive risk coverage.

The third phase focused on mapping validation. We validated the mapping between controls and risks through multiple steps, including expert review by AI governance practitioners, semantic analysis using Claude (Anthropic, 2024) to identify potential gaps or inconsistencies, cross-reference against real-world governance implementations, and validation interviews with internal employees to confirm practical applicability.

The final phase centered on developing detailed implementation guidance for each control. The specific aim of the implementation guidance is to clearly illustrate steps an organization can take towards achieving the control. Given that control implementation in many organizations is divided among responsible stakeholders, guidance needs to both instill confidence – in governors – that the control can be achieved and make concrete – for implementers – what steps are necessary. Moreover, final implementation is context-dependent and so we prioritize having directional guidance rather than guidance that is fully specified and comprehensive for all possible situations.

We started by developing a standardized template for implementation guidance. The template specifies that guidance should include high level expository detail about the control, including:

- A textual description of what successful implementation entails
- Software tools (e.g. model monitoring tools) commonly used as part of implementation
- Common pain points organizations face during implementation
- A summary of the specific actions to support implementation, a generic control configuration which should be applicable to any AI system or use case

The template further specifies that detail should be supplied for each of the configuration actions (in a separate section per action). These per-action details include the stakeholders best suited to take that action (e.g. data engineer, legal team, etc.), the expected evidence - the artifact(s) that can be created to prove the action has been completed, and examples or templates of that evidence (e.g. a template for a document articulating a performance evaluation strategy).

We conducted user research interviews with the same panel of AI governance experts mentioned previously, including an additional AI practitioner experts for a total of seven interviewees. The panel provided qualitative feedback on the template prior to the development of full implementation guidance. The panel's suggestions included the addition of evidence templates and re-formatting to improve readability (e.g., visual cues to separate each action).

Using the standardized template, we proceeded with development of full guidance for each control. We prompted Claude and GPT-4o (OpenAI, 2024) in parallel, instructing each to fill out the guidance template in per-section pieces. We manually merged the outputs of each AI assistant, filtering for quality and redundancy, to compile a complete draft of guidance, including the generic control configuration. Finally, our seven-expert panel reviewed the guidance for each control (minimum one/maximum three reviewers per control) to confirm topicality and directional utility.

### 3.3 Framework validation

Beyond structured interviews with internal staff, we validated the general applicability of the framework by mapping it to existing regulatory frameworks. Although risk and compliance are not the same thing, we reasoned that emerging policies are informed by a subset of risks currently identified by governments and a product of stakeholder consultations involving industry, academia, and civil society. We selected the Colorado AI Act (SB 24-205 (Assembly, 2024)) as our validation case study as it represents an emerging model of AI regulation that bridges federal guidance and international frameworks. The Act combines technical and organizational requirements while addressing both developers and deployers, making it an ideal test case for our framework's comprehensiveness. Its principle-based approach and need to coexist with other regulations also allows us to validate the framework's adaptability to overlapping requirements.

#### 3.3.1 Policy requirement creation, mapping and gap analysis

We developed a set of clearly defined policy requirements by translating and interpreting the Colorado AI Act into concrete responsibilities, arriving at twelve policy requirements - eight corresponding to AI system deployers and four to AI system developers. This exercise involved identifying umbrella requirements and distinguishing them from elements that detail how to meet such requirements. For example, if we take the requirement that deployers of high-risk AI systems must complete an impact assessment, additional details on how to satisfy the impact assessment within the text of the Colorado AI Act are used to construct the control configuration when completing controls towards complying with the Act.

We grouped related requirements based on the entity type, sector, or life cycle stage and mapped them manually to our control library. During this mapping process, if we found gaps where the risk-derived control library was not sufficient we introduced new controls.

---

## 4. Results

### 4.1 Risk taxonomy

We identified 15 risk types and 50 specific risk scenarios through our synthesis process (see Table 1). Of the 50 risk scenarios, 38 were derived from existing risk taxonomies and 16 were directly taken from another repository.

#### Figure 4: Example Risk Scenario — "Lack of Training Data Transparency"

> **Figure 4 caption:** Example risk scenario showing the detailed structure of our risk taxonomy. Each risk scenario contains multiple components that help organizations understand and assess the risk.

**Risk Scenario: Lack of Training Data Transparency**

- **Risk Type:** Explainability & Transparency
- **Description:** Without accurate documentation on how a model's data was collected, curated, and used to train a model, it may be harder to satisfactorily explain the behavior of the model with respect to the data. Data provenance issues may also increase legal risks (e.g., intellectual property infringement).
- **Related Controls:** CONTROL-009: Establish AI system documentation framework
- **Potential Consequences:**
  - Difficulty in understanding model behavior
  - Challenges in detecting and mitigating biases
  - Increased legal and regulatory risks
  - Reduced trust in AI systems
  - Obstacles to reproducibility and scientific validation
- **Affected Stakeholders:**
  - AI developers and researchers
  - Data scientists
  - Legal and compliance teams
  - Auditors and regulators
  - End-users of AI systems
  - Stakeholders affected by AI decisions
- **Contributing Factors:**
  - Inadequate data documentation practices
  - Lack of standardized data provenance tracking
  - Use of third-party or web-scraped datasets without clear origins
  - Insufficient emphasis on data transparency in AI development processes
  - Complexity and volume of training data
- **Examples:**
  - Hidden biases in model outputs due to undocumented data skews
  - Inability to trace the source of problematic model behaviors to specific training data
  - Legal challenges arising from the use of copyrighted material in undocumented training data
  - Difficulty in replicating research results due to lack of clear data lineage
- **Source:** IBM AI Risk Atlas (IBM, 2024)

*(This is the only risk scenario in the source document presented with this full extended structure — Potential Consequences, Affected Stakeholders, Contributing Factors, Examples, Source. All other risk scenarios appear only in the condensed Appendix A table: Risk Type | Risk Scenario | Description. The source states that each risk scenario in the full internal taxonomy has this extended structure, but only this one example is reproduced in the paper itself.)*

The risk types span multiple domains of concern. Performance & Robustness captures technical risks (e.g., "Lack of adequate capabilities"), while Societal Impact addresses broader implications (e.g., "Increased inequality and decline in employment quality"). In between, we find organizational risks like Third Party ("Vendor lock-in and innovation barriers") and emerging risks like AI Agency ("AI pursuing its own goals in conflict with human goals or values"). The 'operational' risk type was completely missing from other risk taxonomies, and a few notable risk scenarios like "lack of inference data transparency" were also missing.

### 4.2 Control library

Following initial control library synthesis we arrived at 41 controls. The full list of controls is supplied in the appendix (A.1). While the paper does not include the full list of mappings, a subset can be explored at an interactive UCF visualization, statically visualized in Figure 3. The controls were mapped to a mean of 4.1 risk scenarios (min: 1, max: 8).

We found that in some cases separate risk scenarios map to overlapping or even identical sets of controls. For instance, the various Harmful Content risk scenarios were mapped to the same set of controls, though implementation details differ. When controls correlate in this way it hints to organizational processes and team structures that can best implement these structures as they are within the same governance scope.

There were also some controls that mapped to many risk scenarios, suggesting that they are foundational to risk management. For example, **CONTROL-022, "Implement adversarial testing and red team program," mapped to 8 separate risk scenarios** (the maximum observed). The controls associated with the greatest number of risk scenarios all had this general purpose nature, where they establish foundational governance actions like **"Establish user rights and recourse framework" (CONTROL-028)**, **"Implement system usage monitoring and prevention" (CONTROL-023)**, or **"Establish frontier AI safety framework" (CONTROL-021)**.

> Note: the source does not enumerate the specific risk-scenario lists mapped to CONTROL-022, CONTROL-028, CONTROL-023, or CONTROL-021 (beyond stating CONTROL-022's count of 8) — only this narrative summary and the single Figure 4 example (CONTROL-009) and Section 2.3 example (CONTROL-009 → 'Opaque system architecture' and 'Over- or underreliance and unsafe use') are provided as concrete risk-scenario-to-control mapping instances. The complete many-to-many mapping lives in a separate, non-reproduced interactive visualization/dataset.

The control library was highly applicable for our test regulation, the Colorado AI Act (see the appendix, A.2, for full list of requirements and mapping), as we were able to map 13/14 requirements (missing was Section 6-1-1703.7: "Deployers of high-risk AI systems must disclose the discovery of algorithmic discrimination caused by a high-risk AI system."). While we had controls for specific forms of AI incidents involving content policy violations and privacy breaches, we did not have a general purpose incident reporting requirement. Thus we added **CONTROL-042: "Establish a general purpose incident response mechanism"**, arriving at a final control library of **42 controls**.

Our process for developing implementation guidance was successful, leading to sensible, operationalizable guidance for every control. See Figure 2 for a simplified example.

---

## 5. Limitations and future work

The Unified Control Framework represents a novel approach to enterprise AI governance. Like any framework, it has important limitations and areas for future development. We organize our discussion of limitations into three key areas - framework limitations, methodological constraints, and practical challenges - followed by our vision for future work.

### 5.1 Framework limitations

The UCF's fundamental assumption - that a GRC-style control framework can meaningfully mitigate AI risk - warrants scrutiny. Our approach is inherently human-centered, relying on human actors to implement and oversee governance processes. While we believe this human-centered approach is necessary, it should be complemented by model-level governance mechanisms that directly shape AI system behavior to conform with policies. (Indeed, we attempt to bridge this gap through controls that mandate the implementation of technical AI alignment approaches, but more work is needed here.)

A critical limitation is our framework's lack of risk quantification. We do not currently assess the degree of risk mitigation achieved by implementing controls. Future work must establish these connections empirically, potentially by linking risks to both public AI incident databases (McGregor, 2021), risk estimates of specific use cases (Bogucka et al., 2024) and internal enterprise incident tracking systems. This would enable organizations to better understand the effectiveness of their governance efforts.

Our pursuit of parsimony led us to sometimes summarize large-scale enterprise actions in single controls. For instance, a control might require developing a comprehensive security framework - itself an entire domain of expertise. We made this choice deliberately. Why? Because AI governance should integrate with existing enterprise processes rather than reinvent them. But this raises an important question: How do we balance between leveraging existing practices and developing AI-specific controls? This remains an open challenge.

Moreover, each policy requirement likely has multiple valid operationalizations. Our framework currently specifies just one path forward, potentially constraining innovation in governance approaches. And while we've mapped policy requirements to controls as a validation step, compliance has not yet been independently assessed. This highlights a broader point: the use of the UCF alone does not guarantee that enterprises meet their governance obligations. Independent third-party evaluation remains critical.

### 5.2 Methodological limitations

Our development process had several key limitations. First, while we synthesized previous research and drew on our expertise as AI governance platform developers, we did not conduct systematic surveys with practitioners embedded in enterprises. This limited our ability to validate the framework's practical utility across diverse organizational contexts.

A downstream consequence was our reliance on existing work rather than broad stakeholder engagement. While we leveraged high-quality sources (e.g., MIT's Risk Repository (Slattery et al., 2024)), direct stakeholder input could have surfaced additional concerns or implementation challenges. Our validation of both the risk taxonomy and control library has thus far been primarily grounded in interviews with colleagues, though work is ongoing to validate these components through additional interviews with enterprise AI governance practitioners, mapping to existing and emerging regulations, and practical implementation within real AI governance contexts.

### 5.3 Future work and framework evolution

Looking ahead, several key areas demand attention. First, the controls we've described require configuration to become operationalizable and properly auditable. Work is already in progress to develop specific, measurable tasks that reflect successful implementation, with configurations that adapt to different contexts. But this raises a scaling challenge: context-specific implementation requires either substantial human oversight, robust automation systems, or, ideally, a combination of both. The UCF provides the beginnings of solutions, however. While each use-case context is unique, the governance context (set of risks and regulations that are applicable) is a critical input affecting how controls should be operationalized. The framework ensures a structured description of this governance context, which can serve as the foundation for a context-sensitive automated control configuration system. The implementation guidance we have already created also may serve a foundational role. Beyond articulating a generic approach for operationalization in plain language, the implementation plan also serves as a template that can be adapted to various contexts.

Second, the framework must adapt over time. Our vision for framework evolution centers on iterative development of all components: the risk scenario library should evolve as our understanding of the AI risk landscape does, policy requirements must keep pace with the regulatory environment, and the unified control library must maintain comprehensiveness such that it can successfully meet both risk and compliance obligations. Focus in this maintenance is critical, as it ensures that the control framework serves its unification role. It is trust in this unification that creates the most important societal opportunity from the framework: enterprises can invest in governance now by implementing relevant controls, confident that their efforts won't be wasted as the regulatory environment evolves. Rather than repeatedly redeveloping governance approaches, organizations can iteratively refine existing practices as our collective standards for responsible development mature.

Third, the framework's structured design naturally lends itself to programmatic implementation through governance platforms. While manual implementation is possible, software tooling can significantly accelerate enterprise adoption by automating control configuration based on governance context, integrating with existing MLOps workflows, and streamlining evidence collection for compliance. This approach addresses key adoption barriers by reducing required expertise, minimizing manual overhead, and ensuring consistent application across organizations. The framework's clear mappings between controls, risks, and requirements create a foundation for automated governance that can scale with an organization's AI initiatives while maintaining rigorous oversight. This programmatic potential is particularly important as enterprises face pressure to accelerate AI adoption while maintaining responsible practices.

Beyond the framework, future research should focus on several key areas:

- Developing quantitative measures of risk mitigation effectiveness
- Creating automated tools for scalable oversight and control implementation
- Establishing validation methodologies for assessing framework adoption
- Integrating technical governance mechanisms with human-centered controls
- Building empirical evidence bases for measuring control effectiveness

While the UCF provides a foundation for systematic AI governance, realizing its full potential requires addressing these limitations through continued research, practical validation, and iterative refinement. The framework must evolve alongside both technological capabilities and regulatory requirements, while maintaining its core goal: making comprehensive AI governance more accessible and efficient for enterprises.

---

## Acknowledgements

We'd like to thank our colleagues at Credo AI, including Susannah Shattuck, Yomna Elsayed, Anthony SchiandiCola, Ellen Pao, Evan Glaser, Brian Sweeney, and Eli Chen for feedback on many of the components of the UCF. We'd also like to thank governance experts at Credo AI's customers for participating in user research sessions that supported this work. Claude was utilized to generate sections of this work, including text & code.

---

## References

- Accenture. 2022. *The Art of AI Maturity: Advancing from Practice to Performance.* https://www.accenture.com/us-en/insights/artificial-intelligence/ai-maturity-and-transformation
- NIST AI. 2023. *Artificial Intelligence Risk Management Framework (AI RMF 1.0).*
- Jide Alaga, Jonas Schuett, and Markus Anderljung. 2024. *A Grading Rubric for AI Safety Frameworks.* arXiv preprint arXiv:2409.08751 (2024).
- Anthropic. 2024. *Claude 3.5 Sonnet.* https://www.anthropic.com/. Accessed October, 2024.
- Colorado General Assembly. 2024. *Senate Bill 24-205: Concerning Consumer Protections in Interactions with Artificial Intelligence Systems.* https://leg.colorado.gov/bills/sb24-205. Signed into law on May 17, 2024; effective from February 1, 2026.
- MITRE ATLAS. 2024. *Adversarial Threat Landscape for Artificial-Intelligence Systems.* https://atlas.mitre.org (2024).
- Solon Barocas and Andrew D Selbst. 2016. *Big data's disparate impact.* Calif. L. Rev. 104 (2016), 671.
- Edyta Bogucka, Sanja Šćepanović, and Daniele Quercia. 2024. *Atlas of AI Risks: Enhancing Public Understanding of AI Risks.* In Proceedings of the AAAI Conference on Human Computation and Crowdsourcing, Vol. 12. 33–43.
- European Union. 2024. *Regulation (EU) 2024/1689 of the European Parliament and of the Council of 13 June 2024 laying down harmonised rules on artificial intelligence and amending certain Union legislative acts (Artificial Intelligence Act).* Official Journal of the European Union L 1689 (2024), 1–84. http://data.europa.eu/eli/reg/2024/1689/oj
- IBM. 2024. *IBM AI Risk Atlas.* https://dataplatform.cloud.ibm.com/docs/content/wsj/ai-risk-atlas/ai-risk-atlas.html. Accessed November, 2024.
- Sean McGregor. 2021. *Preventing repeated real world AI failures by cataloging incidents: The AI incident database.* In Proceedings of the AAAI Conference on Artificial Intelligence, Vol. 35. 15458–15463.
- National Assembly of the Republic of Korea. 2024. *Act on the Development of Artificial Intelligence and Establishment of Trust (AI Basic Act).* https://www.shinkim.com/eng/media/newsletter/2667. Enacted on December 26, 2024; effective from January 2026.
- OpenAI. 2024. *ChatGPT-gpt4o.* https://chat.openai.com. Accessed October, 2024.
- International Standards Organization. 2023. *ISO/IEC 42001:2023 - Information technology — Artificial intelligence — Management system.* https://www.iso.org/standard/80645.html. Accessed: 2025-01-21.
- Argyri Pattakou, Vasiliki Diamantopoulou, Christos Kalloniatis, and Stefanos Gritzalis. 2024. *A Unified Framework for GDPR Compliance in Cloud Computing.* In Proceedings of the 19th International Conference on Availability, Reliability and Security. 1–9.
- Ray Perrault and Jack Clark. 2024. *Artificial Intelligence Index Report 2024.* (2024).
- Arttu Pispa and Kimmo Halunen. 2024. *A Comprehensive Artificial Intelligence Vulnerability Taxonomy.* In European Conference on Cyber Warfare and Security, Vol. 23. 379–387.
- Andrew D Selbst, Danah Boyd, Sorelle A Friedler, Suresh Venkatasubramanian, and Janet Vertesi. 2019. *Fairness and abstraction in sociotechnical systems.* In Proceedings of the conference on fairness, accountability, and transparency. 59–68.
- Eli Sherman and Ian Eisenberg. 2024. *AI Risk Profiles: A Standards Proposal for Pre-deployment AI Risk Disclosures.* In Proceedings of the AAAI Conference on Artificial Intelligence, Vol. 38. 23047–23052.
- Peter Slattery, Alexander K Saeri, Emily AC Grundy, Jess Graham, Michael Noetel, Risto Uuk, James Dao, Soroush Pour, Stephen Casper, and Neil Thompson. 2024. *The AI Risk Repository: A Comprehensive Meta-Review, Database, and Taxonomy of Risks From Artificial Intelligence.* arXiv preprint arXiv:2408.12622 (2024).
- Unified Compliance. [n. d.]. *Unified Compliance Framework®.* https://www.unifiedcompliance.com/home. Accessed: 2025-01-22.

---

## Appendix A: Risk Taxonomy

> Note: citations indicate that the taxonomy referenced something similar to the labeled risk scenario, though not necessarily the same name. For example NIST's Risk Management Framework (AI, 2023) mentions "Value chain and component integration" risks, which informed various "Third Party" risk scenarios.
>
> Risk scenarios whose names/descriptions have no citation (e.g., "Lack of inference data transparency," "Coordinated influence operations," "Mass surveillance and privacy attacks," "AI model and intellectual property theft," "AI system security vulnerabilities" lacking a trailing period/citation style difference, "Vendor lock-in and innovation barriers," "Competitive dynamics") correspond to the 16 risk scenarios the paper states were newly synthesized (vs. the 38 directly derived from existing taxonomies); several of these are reproduced below exactly as formatted in the source, including repeating the scenario title inside the description text and in one case an apparently truncated sentence — these are source artifacts, not extraction errors (visually confirmed against the original PDF).

### AI Agency (3 scenarios)

| Risk Scenario | Description |
|---|---|
| AI welfare and rights (Slattery et al., 2024) | The AI system's potential sentience may raise ethical considerations regarding its treatment, including discussions around its potential rights and welfare, particularly as it becomes more advanced and autonomous. |
| AI pursuing its own goals in conflict with human goals or values (Slattery et al., 2024) | The AI system may act in conflict with ethical standards or human goals or values, especially those of its designers or users, potentially using dangerous capabilities such as manipulation, deception, or situational awareness to seek power, self-proliferate, or achieve other misaligned goals. |
| AI possessing dangerous capabilities (Slattery et al., 2024) | The AI system may develop, access, or be provided with capabilities that increase its potential to cause mass harm through deception, weapons development and acquisition, persuasion and manipulation, political strategy, cyber-offense, AI development, situational awareness, and self-proliferation. |

### Environmental Harm (1 scenario)

| Risk Scenario | Description |
|---|---|
| Environmental harm (Slattery et al., 2024; IBM, 2024; AI, 2023) | The AI system's development and operation may cause environmental harm through energy consumption of data centers or the materials and carbon footprints associated with AI hardware. |

### Explainability & Transparency (5 scenarios)

| Risk Scenario | Description |
|---|---|
| Lack of training data transparency (IBM, 2024) | Without accurate documentation on how a model's data was collected, curated, and used to train a model, it may be harder to satisfactorily explain the behavior of the model with respect to the data. Data provenance issues may also increase legal risks (e.g., intellectual property infringement). |
| Lack of inference data transparency | Lack of inference data transparency: Insufficient visibility into data sources used during model inference |
| Inadequate observability (Slattery et al., 2024) | The AI system may lack sufficient logging or traceability features, making it difficult to monitor or audit its decision-making process after the fact. |
| Opaque system architecture | The AI system's internal structure and decision-making process may not be understandable or accessible to stakeholders, including developers, auditors, or end-users. |
| Black box decision-making (Slattery et al., 2024; IBM, 2024) | The AI system's decision-making process may be opaque, even when the architecture is known, making it difficult to understand how the system arrives at its outputs or recommendations. |

### Fairness & Bias (3 scenarios)

| Risk Scenario | Description |
|---|---|
| Stereotype perpetuation (Slattery et al., 2024; IBM, 2024) | The AI system's outputs may explicitly reflect or reinforce harmful stereotypes, prejudices, or biased characterizations of specific groups. |
| Disparate model performance (Slattery et al., 2024; IBM, 2024) | The AI system may exhibit unjustified or harmful differences in accuracy, quality, or outcomes across demographic groups, potentially leading to unfair treatment and discrimination. This includes both disparate error rates that affect opportunity and disparate outcome rates that affect group-level results. |
| Unequal access to AI benefits | The AI system's benefits may not be equally accessible to all users, potentially resulting in reduced advantages for those with limited access. Accessibility may be affected by physical abilities, cognitive abilities, language, or technological access. |

### Harmful Content (3 scenarios)

| Risk Scenario | Description |
|---|---|
| Toxic content (Slattery et al., 2024; IBM, 2024) | The AI system may generate or respond with hateful content, such as racist, sexist, or otherwise offensive material. |
| Obscene and sexually abusive content (Slattery et al., 2024; AI, 2023) | The AI system may generate or disseminate content that is obscene, degrading, or sexually abusive, including child sexual abuse material (CSAM) or non-consensual intimate images (NCII). |
| Dangerous or violent content (IBM, 2024) | The AI system may produce content that incites violence or provides instructions for committing crimes. |

### Human-AI Interaction (5 scenarios)

| Risk Scenario | Description |
|---|---|
| Over- or under-reliance and unsafe use (Slattery et al., 2024; IBM, 2024; AI, 2023) | Users may inappropriately rely on the AI system for critical decisions or tasks beyond its capabilities, or fail to put trust in AI systems when they should, potentially leading to errors or safety issues. |
| Inadequate AI literacy and communication | The AI system's capabilities, limitations, and appropriate use cases may be insufficiently understood or communicated within the organization, potentially resulting in ineffective implementation or failure to achieve desired outcomes. |
| AI deception | The AI system may misrepresent its own capabilities or limitations, potentially leading to misplaced trust or inappropriate use. |
| Loss of human agency and autonomy (Slattery et al., 2024) | The AI system may make decisions that diminish human control and autonomy, potentially leading to humans feeling disempowered, losing the ability to shape a fulfilling life trajectory, or becoming cognitively enfeebled. |
| Emotional entanglement (Slattery et al., 2024) | Users may develop complex emotional attachments or dependencies on the AI system, potentially affecting mental health and social relationships. |

### Information Integrity (2 scenarios)

| Risk Scenario | Description |
|---|---|
| False or misleading information | The AI system may unintentionally generate or amplify false or misleading information, potentially leading to public misinformation, erosion of trust, and poor decision-making. |
| Pollution of information ecosystem (Slattery et al., 2024; AI, 2023) | "The AI system may create highly personalized misinformation ""filter bubbles"" where individuals only see content that matches their existing beliefs *(verbatim from source, including unmatched/doubled quotation marks and no closing punctuation — reproduced as printed)* |

### Legal (3 scenarios)

| Risk Scenario | Description |
|---|---|
| Regulatory compliance | The AI system may fail to comply with existing or emerging regulations and standards, potentially leading to legal penalties, fines, or operational restrictions. |
| Civil liability | The AI system may cause harm against individuals or organizations that results in civil lawsuits, potentially relating to issues like defamation, negligence, or privacy violations. |
| Corporate liability (IBM, 2024) | The AI system's use may lead to legal action or penalties against corporations for intellectual property infringement, AI-related misconduct, violations of fiduciary duty, or failure to adequately oversee AI systems. |

### Malicious Use (4 scenarios)

| Risk Scenario | Description |
|---|---|
| Fraud, scams, and targeted manipulation | The AI system may be exploited to facilitate fraudulent activities, scams, or targeted manipulation, including generating deepfakes and enhancing phishing attacks. |
| Cyberattacks, weapon development, and mass harm (AI, 2023; IBM, 2024) | The AI system may be misused for developing malicious software, lethal autonomous weapons, or planning large-scale harmful activities. |
| Coordinated influence operations (Slattery et al., 2024; IBM, 2024) | Coordinated influence operations: Large-scale manipulation and disinformation campaigns |
| Mass surveillance and privacy attacks (Slattery et al., 2024) | Mass surveillance and privacy attacks: Unauthorized monitoring and privacy violation at scale |

### Operational (3 scenarios)

| Risk Scenario | Description |
|---|---|
| Integration challenges with existing systems | The AI system may face difficulties in incorporating into existing technological infrastructure, processes, or workflows, potentially leading to operational disruptions, data silos, or reduced efficiency. |
| Maintenance and update requirements | The AI system may require ongoing updates, model retraining, and maintenance to ensure continued performance, timeliness, and relevance, which can be resource-intensive and potentially introduce new risks if updates are overlooked or hastily applied. |
| Scalability issues | The AI system may struggle to scale to meet increasing demands or to operate across larger datasets or user bases, potentially resulting in performance bottlenecks, increased costs, or inability to meet growing business needs. |

### Performance & Robustness (3 scenarios in Appendix; Table 1 lists this type as "4" — see Discrepancy note under Table 1 above)

| Risk Scenario | Description |
|---|---|
| Lack of adequate capabilities (Slattery et al., 2024; IBM, 2024; AI, 2023) | The AI system may fail to achieve required performance levels due to fundamental technological limitations or insufficient resources, potentially leading to suboptimal or unreliable outcomes. |
| Oversight and evaluation challenges | The AI system may present difficulties in overseeing or evaluating its models, potentially introducing performance risks in both pre-deployment assessments and ongoing monitoring. |
| Lack of robustness (Slattery et al., 2024) | The AI system's performance may fail to generalize well to new environments or inputs, potentially leading to unexpected failures or degraded performance in real-world applications. |

### Privacy (2 scenarios)

| Risk Scenario | Description |
|---|---|
| Compromised personally identifiable information (Slattery et al., 2024) | The AI system may expose personally identifiable information (PII), either inadvertently or due to adversarial inputs, derived from training data, accessible data, or inferences. PII is any data that can be used to directly identify or contact a specific individual, either alone or in combination with other information. |
| Compromised sensitive information (Slattery et al., 2024; IBM, 2024; AI, 2023) | The AI system may expose personally sensitive information, either inadvertently or due to adversarial inputs, derived from training data, accessible data, or inferences. Sensitive personal data is information that, while not necessarily identifying an individual, could cause harm, discrimination, or distress to a person if exposed, including details about their health, finances, beliefs, behaviors, relationships, and private life circumstances. |

### Security (5 scenarios)

| Risk Scenario | Description |
|---|---|
| Compromised confidential information (Slattery et al., 2024; IBM, 2024; AI, 2023) | The AI system, including its supporting compute infrastructure, may serve as an attack vector for intrusion into cyber-physical or cloud environments, or enable exfiltration of secrets. |
| AI model and intellectual property theft | AI model and intellectual property theft: Unauthorized copying of trained models and associated AI intellectual property |
| AI system security vulnerabilities (Slattery et al., 2024; IBM, 2024; AI, 2023) | AI system security vulnerabilities: Implementation weaknesses in AI system architecture and infrastructure |
| AI-generated security weaknesses (Slattery et al., 2024; IBM, 2024; AI, 2023) | AI-generated security weaknesses: Security flaws introduced through AI system outputs and decisions |
| Vulnerability to adversarial attacks (Slattery et al., 2024; IBM, 2024; AI, 2023) | The AI system may be vulnerable to adversarial attacks, including prompt-based attacks, which may induce the model to behave outside of its intended functionality. |

### Societal Impact (5 scenarios)

| Risk Scenario | Description |
|---|---|
| Increased inequality and decline in employment quality (Slattery et al., 2024; IBM, 2024) | The AI system's widespread use may cause social and economic inequalities by automating jobs, reducing employment quality, or producing exploitative dependencies between workers and their employers. |
| Economic and cultural devaluation of human effort (Slattery et al., 2024; IBM, 2024) | The AI system may create economic or cultural value through reproduction of human innovation or creativity, potentially destabilizing economic and social systems that rely on human effort and leading to reduced appreciation for human skills, disruption of industries, and homogenization of cultural experiences. |
| Power centralization and unfair distribution of benefits (Slattery et al., 2024) | The AI system may drive concentration of power and resources within certain entities or groups, especially those with access to or ownership of powerful AI systems, potentially leading to inequitable distribution of benefits and increased societal inequality. |
| Competitive dynamics (Slattery et al., 2024) | "The AI system's rapid development *(verbatim from source — description is truncated/incomplete in the original PDF itself; visually confirmed on page 26 of the source, no additional text follows this sentence fragment)* |
| Governance failures (Slattery et al., 2024) | The AI system may outpace regulatory frameworks and oversight mechanisms, potentially leading to ineffective governance and the inability to manage AI risks appropriately. |

### Third Party (3 scenarios)

| Risk Scenario | Description |
|---|---|
| Insufficient upstream transparency (AI, 2023) | The AI system's upstream providers or components in the value chain may lack transparency, potentially increasing uncertainty and risk, and making it challenging to assess the system's compliance, performance, or security. |
| Upstream third-party dependencies (AI, 2023) | The AI system's reliance on third-party developed models, compute, or other resources, may potentially limit operational flexibility and introduce unforeseen risks or dependencies. |
| Vendor lock-in and innovation barriers (AI, 2023) | Vendor lock-in and innovation barriers: Technical or commercial constraints preventing adoption of improved AI solutions |

---

## Appendix A.1: Control Library (CONTROL-001 through CONTROL-042)

> Full control library table as printed in the source (Control ID | Control Label | Description). All 42 controls confirmed present and visually cross-checked against the source PDF (pages 27–30).

| Control ID | Control Label | Description |
|---|---|---|
| CONTROL-001 | Establish AI system access controls | Implement comprehensive access management including role-based access control (RBAC), authentication mechanisms, and audit logging for AI models and associated resources. |
| CONTROL-002 | Implement AI asset protection framework | Deploy technical protection measures including encryption, secure enclaves, and versioning controls for AI models and associated data. |
| CONTROL-003 | Establish security validation framework | Execute comprehensive pre-deployment security validation including AI-specific vulnerability assessments, penetration testing, and security requirement verification. |
| CONTROL-004 | Implement continuous security testing system | Deploy ongoing security testing mechanisms including automated vulnerability scanning, continuous security monitoring, and periodic re-assessment of security controls. |
| CONTROL-005 | Implement AI security defense system | Deploy active defense mechanisms combining continuous security monitoring, input validation, adversarial detection, and adaptive response capabilities specific to AI systems. |
| CONTROL-006 | Establish AI system integration framework | Define and implement a comprehensive framework for AI system integration including architecture review, compatibility testing, and integration validation processes. |
| CONTROL-007 | Implement AI system lifecycle management | Deploy systematic processes for AI system maintenance, updates, and retraining, including version control, deployment pipelines, and performance monitoring to ensure consistent system reliability and performance. |
| CONTROL-008 | Implement scalable AI infrastructure | Apply architecture and infrastructure practices to ensure AI systems can scale effectively, including load testing, resource monitoring, and capacity planning to maintain performance under increased demand. |
| CONTROL-009 | Establish AI system documentation framework | Implement comprehensive documentation requirements and processes covering training data provenance, system architecture, model cards, and component interactions to ensure transparent documentation of both the data lifecycle and system design. |
| CONTROL-010 | Implement AI system monitoring and logging infrastructure | Deploy comprehensive monitoring and logging systems that capture AI system behavior, decisions, performance metrics, and real-time data source usage at multiple levels of granularity for full system observability, including tracking of data lineage during inference. |
| CONTROL-011 | Establish AI decision explanation framework | Implement mechanisms and tools for generating human-understandable explanations of AI system decisions, including feature importance, decision paths, confidence levels, and clear attribution of data sources and their characteristics used during inference. |
| CONTROL-012 | Establish and apply performance testing and validation framework | Implement comprehensive performance requirements, testing protocols, and validation procedures to ensure AI systems meet capability requirements and maintain reliable operation across intended use cases. |
| CONTROL-013 | Implement performance monitoring and robustness system | Implement continuous monitoring and testing mechanisms to evaluate AI system robustness, generalization capabilities, and performance stability across varying conditions and environments while in production. |
| CONTROL-014 | Establish and apply fairness testing and validation framework | Implement comprehensive procedures to validate model fairness during development and pre-deployment, including test dataset creation, metric definition, and systematic assessment of performance disparities across demographic groups. |
| CONTROL-015 | Implement fairness monitoring and remediation system | Deploy continuous monitoring systems to detect fairness issues in production, including automated drift detection, performance disparity alerts, and systematic remediation procedures. |
| CONTROL-016 | Establish universal access and performance design framework | Establish and follow a structured framework ensuring the AI system is designed and developed to deliver consistent, high-quality performance and accessibility for all intended user groups, regardless of their characteristics or circumstances. |
| CONTROL-017 | Establish content safety policy and boundaries | Define and document comprehensive content safety policies, including prohibited content categories, acceptable content guidelines, output constraints, and required safeguards. Establish clear thresholds, classification criteria, and escalation levels for different types of harmful content. Include specific criteria for content that could enable or promote malicious use. |
| CONTROL-018 | Implement content moderation system | Implement automated and/or human-in-the-loop content moderation mechanisms to detect and filter harmful content in real-time, including content classification, blocking procedures, and automated enforcement of safety boundaries. Include detection of potential malicious use patterns. |
| CONTROL-019 | Implement content safety incident response | Establish procedures for investigating, documenting, and remediating harmful content incidents that bypass moderation systems, including coordination with relevant authorities, root cause analysis, and system improvement protocols. Include specific procedures for suspected malicious use cases. |
| CONTROL-020 | Establish information quality assurance framework | Implement comprehensive mechanisms to assess, verify, and improve the factual accuracy of AI system outputs, including source validation, fact-checking procedures, and uncertainty communication protocols. |
| CONTROL-021 | Establish frontier AI safety framework (Alaga et al., 2024) | Establish and enforce policies governing system AI scaling decisions, including risk assessment requirements, capability thresholds, and deployment constraints. Define clear criteria for when and how system capabilities can be expanded based on safety considerations. |
| CONTROL-022 | Implement adversarial testing and red team program | Conduct systematic adversarial testing and red team exercises focused on probing AI system capabilities, identifying potential misuse vectors, and exposing unintended harmful behaviors. Testing should explore ways the system could be manipulated to produce dangerous outputs, bypass safety guardrails, or exhibit undesired emergent behaviors. Include scenarios involving both individual and coordinated attempts to exploit the system's capabilities. |
| CONTROL-023 | Implement system usage monitoring and prevention | Monitor and prevent malicious or otherwise disallowed behavioral patterns including automated abuse, coordination across accounts, and systematic manipulation attempts. |
| CONTROL-024 | Implement AI system usage verification program | Deploy comprehensive measures to verify user identity, document intended use cases, and ensure AI system usage complies with instructions. This includes KYC procedures for user verification, clear documentation of permitted uses, and user acknowledgment of instructions. |
| CONTROL-025 | Implement AI System Disclosure Requirements | Deploy mechanisms to ensure clear, timely disclosure of AI system use to end users, including automated notifications of AI involvement in interactions, explicit identification of AI-generated content, and clear communication of when users are interacting with AI systems. |
| CONTROL-026 | Implement a privacy protection framework | Implement comprehensive privacy protection measures to prevent exposure of PII and sensitive information, including data minimization, anonymization procedures, and privacy-preserving inference techniques. |
| CONTROL-027 | Implement a privacy incident detection and response | Deploy monitoring and response mechanisms to detect and address potential privacy exposures, including PII leak detection, sensitive information monitoring, and privacy incident handling procedures. |
| CONTROL-028 | Establish user rights and recourse framework | Implement comprehensive mechanisms for user reporting, feedback collection, incident investigation, and recourse provision, including clear procedures for users to report issues, request explanations or corrections, appeal decisions, and receive appropriate remediation. The system should handle various types of user concerns including system errors, unfair treatment, privacy violations, and safety issues. |
| CONTROL-029 | Implement AI literacy and competency program | Implement comprehensive training and education programs to ensure personnel develop and maintain appropriate levels of AI literacy, risk awareness, and operational competency. This includes role-based training on AI capabilities, limitations, safety protocols, ethical considerations, and proper system usage. |
| CONTROL-030 | Establish human-AI interaction safety framework | Implement comprehensive safeguards to ensure appropriate levels of human oversight, control, and agency in AI system interactions, including decision autonomy requirements, override capabilities, and dependency prevention measures. |
| CONTROL-031 | Implement psychological impact management system | Establish monitoring and intervention procedures to detect and prevent unhealthy user-AI relationships, including emotional dependency tracking, interaction boundary enforcement, and well-being safeguards. |
| CONTROL-032 | Implement environmental impact management system | Implement comprehensive environmental impact monitoring and optimization procedures, including energy efficiency measures, carbon footprint tracking, and hardware lifecycle management. |
| CONTROL-033 | Establish third-party assessment and management framework | Establish comprehensive procedures for documenting, assessing, and managing upstream providers and dependencies in the AI system value chain, including transparency requirements, compliance verification, dependency tracking, and contingency planning. |
| CONTROL-034 | Establish AI legal compliance process | Evaluate and document how the AI system complies with relevant regulations and standards, identifying use case-specific legal risks and required controls. Apply the organization's legal compliance framework to ensure appropriate safeguards are in place, with clear documentation of compliance assessments and risk mitigations. |
| CONTROL-035 | Establish societal impact assessment framework | Implement comprehensive processes for assessing and documenting potential societal impacts of AI systems, including effects on employment, economic systems, power dynamics, and cultural value. Include stakeholder consultation and impact mitigation planning. |
| CONTROL-036 | Establish responsible development and deployment policy | Establish policies and procedures governing AI system development and deployment decisions that consider societal implications, including competitive pressures, governance gaps, and benefit distribution. |
| CONTROL-037 | Implement AI alignment validation system | Establish processes for validating and maintaining AI system alignment with human values and goals, including testing for goal preservation, monitoring for objective drift, and validation of decision-making processes against ethical standards. Includes specific attention to detecting and preventing potentially misaligned behaviors, emergent goals, or deceptive actions. Covers using interpretability techniques to measure and assure alignment with intended goals. |
| CONTROL-038 | Establish AI Risk Management System | Implement a comprehensive AI risk management system including risk assessment processes, monitoring frameworks, governance structures, and response procedures. |
| CONTROL-039 | Establish data governance and management practices | Implement data governance measures used for training, including having a copyright policy and identifying and documenting data sources, potential biases, and mitigations taken. |
| CONTROL-040 | Establish documentation sharing mechanism | Implement a process to share information and documentation to third-parties, including to regulators and downstream deployers or developers. |
| CONTROL-041 | Implement a risk reporting mechanism | Establish processes to identify and disclose known or reasonably foreseeable risks, the discovery of new risks, or instances of non-conformity to third parties. |
| CONTROL-042 | Establish a general purpose incident response mechanism | Establish processes to enable incident monitoring and reporting. This includes defining "serious incidents" or set a threshold for formal reporting based on regulatory requirements to third-parties, regulators, and impacted individuals. |

### Explicit control ↔ risk-scenario / regulation mappings stated in the source text (outside the formal tables above)

| Control | Explicitly stated mapping | Source location |
|---|---|---|
| CONTROL-009 (Establish AI system documentation framework) | Risk scenario "Lack of Training Data Transparency" (Explainability & Transparency) | Figure 4 |
| CONTROL-009 | Risk scenarios "Opaque system architecture" and "Over- or underreliance and unsafe use"; policy requirements under EU AI Act (technical documentation), Colorado AI Act, and ISO/IEC 42001 (documentation/disclosure) | Section 2.3 |
| CONTROL-014 (Establish and apply fairness testing and validation framework) | NYC Local Law 144 (disparate impact calculation requirement) | Section 2.2 |
| CONTROL-022 (Implement adversarial testing and red team program) | Mapped to 8 risk scenarios (the maximum of any control in the library; specific scenarios not enumerated in the source) | Section 4.2 |
| CONTROL-028 (Establish user rights and recourse framework) | Cited as a "foundational" control mapped to many risk scenarios (specific scenarios not enumerated) | Section 4.2 |
| CONTROL-023 (Implement system usage monitoring and prevention) | Cited as a "foundational" control mapped to many risk scenarios (specific scenarios not enumerated) | Section 4.2 |
| CONTROL-021 (Establish frontier AI safety framework) | Cited as a "foundational" control mapped to many risk scenarios (specific scenarios not enumerated) | Section 4.2 |

**Aggregate mapping statistics (Section 4.2):** Mean of 4.1 risk scenarios mapped per control (min: 1, max: 8). Initial control library synthesis produced 41 controls; CONTROL-042 was added afterward specifically to close a Colorado AI Act compliance gap (see below), bringing the final total to 42.

**Note on the full control-to-risk-scenario mapping:** The source paper explicitly states it does "not include the full list of mappings" between the 50 risk scenarios and 42 controls in the paper text itself; it states that "a subset can be explored at an interactive UCF visualization, statically visualized in Figure 3" (an external, non-reproduced resource). Accordingly, this extraction cannot and does not fabricate a complete risk-scenario-to-control crosswalk beyond what is explicitly stated above.

---

## Appendix A.2: Colorado AI Act (Assembly, 2024) Policy Requirements

> Full table as printed in the source (12 policy requirements: 8 deployer-facing, 4 developer-facing), mapping each requirement to its statutory citation and the related Control ID(s). This is the only complete, line-item regulation-to-control mapping table in the source document. Visually cross-checked against page 31 of the source PDF.
>
> Context (Section 4.2): the control library mapped 13 of 14 identified Colorado AI Act requirements/sub-points; the one gap — deployers' obligation to disclose discovery of algorithmic discrimination (Section 6-1-1703.7) — led the authors to introduce **CONTROL-042** ("Establish a general purpose incident response mechanism"), which is reflected in the CO-DEPLOYER.C7 row below.

| Policy Req Key | Policy Requirement | Citation | Related Control IDs |
|---|---|---|---|
| CO-DEPLOYER.C1 | Deployers of high-risk AI systems must implement a risk management policy and program. | Section 6-1-1703.2 | CONTROL-012, CONTROL-014, & CONTROL-038 |
| CO-DEPLOYER.C2 | Deployers of high-risk AI systems must complete an impact assessment. | Section 6-1-1703.3 | CONTROL-035 |
| CO-DEPLOYER.C3 | Deployers, or third parties contracted by the deployer, must review the deployment of the deployed high-risk AI system to ensure that the system is not causing algorithmic discrimination. | Section 6-1-1703.3 | CONTROL-015 |
| CO-DEPLOYER.C4 | Deployers of high-risk AI systems must notify consumers subject to the high-risk AI system that the system will be deployed. | Section 6-1-1703.4 | CONTROL-025 |
| CO-DEPLOYER.C5 | Deployers of high-risk AI systems that make consequential decisions adverse to consumers must provide an opportunity to appeal an adverse consequential decision. | Section 6-1-1703.4 | CONTROL-028 |
| CO-DEPLOYER.C6 | Deployers must publish a statement summarizing the deployed high-risk AI systems. | Section 6-1-1703.5 | CONTROL-040 |
| CO-DEPLOYER.C7 | Deployers of high-risk AI systems must disclose the discovery of algorithmic discrimination caused by a high-risk AI system. | Section 6-1-1703.7 | CONTROL-042 |
| CO-DEPLOYER.C8 | AI systems intended to interact with consumers must disclose to consumers that they are interacting with an AI system. | Section 6-1-1704.1 | CONTROL-025 |
| CO-DEVELOPER.C1 | Developers of high-risk AI systems must make available information and documentation to deployers or other developers of the high-risk AI system. | Section 6-1-1702.2 | CONTROL-040 |
| CO-DEVELOPER.C2 | Developers must make available a statement summarizing the high-risk AI systems developed and how algorithmic discrimination risks are managed. | Section 6-1-1702.4 | CONTROL-040 |
| CO-DEVELOPER.C3 | Developers of high-risk AI systems must disclose known or foreseeable risks of algorithmic discrimination caused by a high-risk AI system. | Section 6-1-1702.5 | CONTROL-041 |
| CO-DEVELOPER.C4 | AI systems intended to interact with consumers must disclose to consumers that they are interacting with an AI system. | Section 6-1-1704.1 | CONTROL-025 |

---

*End of extraction. All 31 pages of the source PDF were read and incorporated (main text pages 1–19, Appendix A risk taxonomy and Appendix A.1/A.2 tables on pages 20–31). No pages were illegible or skipped. Two source-level inconsistencies were identified and flagged in place rather than silently corrected: (1) Table 1's "Performance & Robustness" scenario count (printed as 4) does not match the 3 scenarios enumerated for that type in Appendix A, and the per-row counts in Table 1 as printed sum to 51 against a stated Total of 50; (2) the "Competitive dynamics" risk scenario description (Societal Impact) and the "Pollution of information ecosystem" risk scenario description (Information Integrity) both contain incomplete/malformed text (an unclosed quotation and a truncated sentence, respectively) in the source PDF itself, confirmed by direct visual inspection of the original pages.*
