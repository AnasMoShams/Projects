Understanding and categorising

This section analyses key topics within the **LMSYS** Chatbot Arena data.

It aims to analyse the prompts given by users and recognise key topics. An initial categorisation will also be created for further analysis. As the prompts represent what users actually enter, this was analysed in detail.

Analysis The pre-processed training and test data was imported and merged for analysis.

The following fields were analysed:
id
prompt
response_a
response_b
An extra ‘source’ field was added to the data to recognise whether entries belonged to the training or test data.
Summary
Training	57,**477**
Test	3
Overall	57,**480**
### Prompt Analysis
An ‘inspect_prompt()’ function was created to analyse prompts. These are presented in **JSON** format and so the function is able to recognise:
Well formed **JSON**.
Empty prompts.
Poorly formed **JSON**.
Text-only prompts.
Conversations were then analysed and split into messages.
Three new fields were added:
parsed_messages – the messages within a conversation.
prompt_status – the prompt analysis outcome.
message_count – the number of messages in a conversation.
### Analysis Outcome
prompt_status	Number
Valid **JSON**	57,**480**
Empty	0
Poorly formed **JSON**	0
Text only	0
All prompts were successfully analysed and so further processing was unnecessary.

### Message Analysis

Analysis was undertaken to assess the number of messages typically present in a conversation.
Summary
Number of conversations: 57,**480**.
With 1 message: 49,**940** (86.88%).
With >1 message: 7,**540** (13.12%).
Mean messages per conversation: 1.24.
It can be seen that the majority of conversations comprise just one user message. A smaller number of conversations contain more than one message and often involve follow-up queries.
### Keyword Analysis
Keywords were analysed using CountVectorizer from Scikit-learn.
Analysis undertaken comprised:
Elimination of English stop-words.
Identification of unigrams and bigrams.
Recognition of the top 40 keywords and/or bi-grams.
### Top Keywords
Keyword	Count
write	8,**107**
like	6,**400**
use	5,**361**
make	5,**171**
time	4,**787**
answer	4,**443**
following	4,**194**
text	4,**163**
want	4,**142**
new	3,**950**
A bar graph was produced to illustrate the most commonly occurring keywords.
Whilst this has given some insight into typical user queries, high keyword frequency does not always equate to relevant topics and so this was not taken as definitive topic analysis.
Categorisation
Seven broad categories were initially created, informed by the above analysis.
A rule-based, multi-label categorisation method was then applied. Specific keyword lists were used to determine the appropriate categories for each conversation.
Category	Definition
Programming	Programming, coding, software, problem solving and algorithms.
Education	Science, maths, research and elucidation.
Writing	Content and essay writing.
Business	Commerce, marketing, financial and economic areas.
Health & Lifestyle	Health, physical activity, nutrition and general lifestyle.
Creative & Funny	Gaming, film, music, humour and content creation.
Translation & Languages	Language translation, grammatical and punctuation analysis.
Other	Topics falling outside the specified categories.
Conversations were analysed to determine which categories they fitted into.
The multi-label categorisation allows for more than one category to apply to a conversation.
For instance, a conversation relating to Python function construction could be categorised as both Programming and Writing.
### Analysis Outcome
Category	Number of Conversations
Other	33,**773**
Writing	11,**794**
Programming	5,**766**
Education	4,**930**
Creative & Funny	3,**955**
Translation & Languages	2,**692**
Health & Lifestyle	1,**975**
Business	1,**964**
Note: As multi-label categorisation was implemented, a single conversation can fall into more than one category. Hence, the category totals are not equal to the overall conversation count.
Single label versus multi-label analysis
Analysis was undertaken to assess how often multi-topic conversations arose.
### Analysis Outcome
Categorisation type	Number of Conversations
Single label	50,**474**
Multi-label	7,**006**
No label	0
Conversations were allocated a mean of 1.16 topics.
This re-iterates that predominantly, conversations are associated with one topic. However, there is also a smaller section of conversations which relate to more than one topic.
A bar graph was also produced to display the number of topics allocated to each conversation.
Topic intersection analysis
Analysis was undertaken of those conversations that fell into more than one category. Examples of topic intersections are:
Programming and Writing – conversations relating to code and programming guidance.
Programming and Education – queries and elucidation relating to more technical areas.
Health & Lifestyle and Creative & Funny – health and creative related conversations.
This analysis illustrates the value of the multi-label categorisation, and the potential issues if all conversations were restricted to just one category.
### Categorisation Validation
Various validation processes were undertaken to ensure the reliability of the categorisation analysis.
These included:
Analysis of conversations with no allocated categories.
Investigation of repeated categories.
Confirmation that only permitted categories had been allocated.
### Analysis Outcome
Analysis type	Result
Conversations with no categories	0
Repeated categories	0
Disallowed categories	0
In addition, a limited selection of example prompts were analysed to further evaluate the categorisation function and determine the categories it attributed to a conversation.
### Generated Output
The following output was produced from the analysis:
Figure(s)
Most_frequency_word_in_prompet.png
Most_commen_tpics_in_conversations.png
Number_of_topics_per_convarsation.png
Table(s)
message_distribution.csv

This output graphically and in tabular format summarises the analysis undertaken.

Limitations and Points for Consideration At present, categorisation is undertaken using defined keywords and does not involve semantic awareness. For this reason:

Conversations may be categorised according to specific, rather than true, meanings of words. Broad keywords can lead to incorrect categorisations. Not all topics may be covered by the defined categories. Furthermore, the ‘Other’ category is reasonably extensive. This suggests that further categories may need to be created and/or enhanced categorisation techniques implemented.

Therefore, the current categorisation should be viewed as preliminary analysis only and not as definitive ‘ground truth’.

Conclusion

This section has enabled initial analysis of the topics and conversational nature of data within the **LMSYS** Chatbot Arena. Typical keywords have been recognised. Message numbers per conversation have been analysed. Initial categories have been defined and intersections between topics have been investigated.

The analysis has thus provided a basis upon which to build further aspects of the project. These include additional text analysis, further development of the category definitions, manual annotation and enhanced topic categorisation.