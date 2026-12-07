Task 1 & Task 2 — Topic Understanding and Category Design
=========================================================

1\. Topic Understanding and Category Design
-------------------------------------------

This involves gaining an understanding of the themes present within the LMSYS Chatbot Arena dataset.

As it reflects a user's true input, the prompt column was analysed to determine what the topics within the conversation were.

### Common Topics

Keyword analysis was undertaken to explore commonly used key words and/or phrases.

Words and phrases associated with programming, maths, information and teaching were often used.

Although common words may suggest particular topics, key words are only used here at an early stage as they do not always accurately reflect a topic.

### Topic Overlap

It is possible for more than one topic to be present within one conversation.

For instance:

*   Creating Python code to analyse financial data can relate to both the Programming & Technology and Business topics.
    
*   Describing science can relate to both Education & Science and General Knowledge.
    

Topic overlap is therefore likely to occur.

### Classification Approach

Multi-label classification was chosen as several topics can be covered within one conversation.

### Managing Non-matching and Multi-topic Conversations

The following guidelines were set:

*   Single topic conversations will be labelled with one category.
    
*   Multi-topic conversations will be labelled with several categories.
    
*   Conversations which cannot be labelled under an existing category will be placed within Other.
    
*   Unclear conversations will need further manual investigation.
    

2\. Category Design
-------------------

Drawing on both the exploratory analysis and knowledge of how chatbots are typically used, ten initial categories were identified.

CategoryDescriptionExampleProgramming & TechnologyProgramming, coding, fault finding and technologyWrite a Python functionEducation & ScienceMaths and teaching of theory and scienceExplain Newton's lawsWriting & Content CreationProducing emails, articles, essays and/or summariesWrite a professional emailGeneral KnowledgeInformation, including historical and geographical factsWhat is the capital of France?BusinessAreas including business, marketing, economics and financeExplain digital marketingHealth & LifestyleHealth and wellbeing together with nutrition and everyday lifeWhat are the health benefits of exercise?Creative & EntertainmentCreative writing, poetry, games and entertainmentWrite a short storyAdvice & RecommendationsAdvice and guidance for decision makingWhich laptop should I purchase?Translation & LanguagesTranslation, grammar and language teachingTranslate this paragraphOtherConversations which cannot be labelled under the above categoriesUnclear conversations

### Variations between Categories

*   Education & Science and General Knowledge – Whilst Education emphasises the teaching and comprehension of theory, General Knowledge relates to the acquisition of information.
    
*   Writing & Content Creation and Creative & Entertainment – Whereas Writing concentrates on producing content, Creative & Entertainment emphasises creative and enjoyable content.
    
*   Programming & Technology and Education & Science – Programming relates to coding and finding solutions to technical issues. Education, as above, is concerned with teaching and comprehension of theory.
    
*   Business and Advice & Recommendations – Business relates to business and financial matters. Advice, however, involves more general advice and decision making.
    

3\. Conclusions
---------------

Based on the exploratory analysis, the following conclusions were reached:

*   The prompt column will be analysed for text information.
    
*   Ten initial categories have been identified.
    
*   Multi-label classification will generally be adopted as topic overlap can occur.
    
*   Conversations which cannot be labelled under existing categories will be labelled as Other.
    
*   Keyword analysis is suitable for initial investigation but will not be used as the definitive source of ground truth labelling.
    
*   The identified categories will then be further investigated and adjusted through manual labelling.
    

### Conclusion

The exploratory analysis has enabled an initial understanding of the topics covered in the LMSYS dataset. The identified categories provide a basis upon which to continue with later project work including text processing, labelling, modelling and assessment.