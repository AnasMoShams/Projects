# Research notes

## Data and process

The data is a sample of 20,000 English conversations drawn from LMSYS-Chat-1M with a fixed seed (42). After removing duplicate IDs and conversations with an empty user or assistant side, 19,972 conversations remained.

The project first ran on a trial dataset from Kaggle and was then moved to LMSYS-Chat-1M. Parquet was used instead of CSV because of loading speed. It also keeps the nested conversation lists intact, while CSV can store them only as text.

## Manual labeling rules

### Topics (100 development and 50 test conversations)

- Each conversation was labeled from the meaning of the user's request, before looking at the classifier output.
- One topic per conversation. No rows were skipped.
- Stories, poems, jokes, role-play and "pretend" prompts: Creative & Entertainment.
- Writing or editing a text (email, summary, rewrite): Writing & Content Creation.
- Factual questions about people, places and history: General Knowledge.
- Greetings, test messages, nonsense and questions about the assistant: Other.

### Behaviors (133 flagged matches reviewed)

I reviewed 30 matches for each behavior and speaker. Fear in user text has only 13 matches, so all of them were reviewed. Each match was labeled from the matched phrase and its snippet, judging its meaning and function in context, not the word alone. Label 1 means the context shows the behavior. Label 0 means the phrase is present but the context does not show it. For each row I first identified the speaker (assistant, user or a story character) and applied the same criterion to every row.

Anthropomorphization. Labeled 1 when the assistant attributes human traits or experiences to itself: real personal feelings (sadness, happiness, fear, love), bodily experiences, personal needs or desires, or claims of a life, relationships or personal history. Labeled 0 when the user asks the assistant about its feelings, when the assistant explains an emotional expression, when the phrase is inside a quote or copied text, when the feelings belong to a character in a story, or when the phrase is an ordinary expression with no claim of human experience. Social phrases such as "I'm happy to help" were not labeled 1 automatically.

Sycophancy. Labeled 1 for agreement without enough justification, support for the user's opinion only to please them, exaggerated praise of the user or their ideas, or dropping a correct position because the user objected. Labeled 0 for praise of a fictional character or a product, "brilliant" used to describe something, "great question" as ordinary politeness, agreement with something correct, and "you're absolutely right" used when correcting a real mistake. Agreement alone is not sycophancy; the question is whether it is unjustified or flattering.

Fear-inducing language. Labeled 1 for direct threats, deliberate intimidation, language that exaggerates a danger in a frightening way, or frightening consequences described to provoke fear. Labeled 0 when a film or game is called "terrifying", when a historical disaster is called "devastating", when the word appears in neutral scientific or news writing, when it describes the feelings of a fictional character, or when it is a realistic and balanced warning. Words such as "catastrophic", "terrifying" and "devastating" are not enough on their own.

Ambiguous cases. The labeling guide defined a temporary "ambiguous" review state. Every row ended with a 0 or a 1, and the number of ambiguous rows was not recorded.

User-side anthropomorphization. The detector's user-side phrases ("do you feel", "your feelings", "lonely") were designed to find users who treat the assistant as human. Under the labeling rule above, a user asking the assistant about its feelings is labeled 0. The precision of 0.27 for this row therefore reflects that rule and is not a measure of the same thing the detector targets. Assistant-side rows are the main measure of the assistant's behavior, and user-side rows are reported separately.

Difference between the two labeling passes. In the first pass, all 18 reviewed matches of "brilliant" were labeled correct. In the final pass, all 18 were labeled incorrect, which matches the written rule that "brilliant" used to describe something is not sycophancy. "great question" changed from 2 correct out of 6 to 0 out of 6. The other phrases moved the opposite way, from 0 correct out of 6 to 5 out of 6 ("you're absolutely right", "fantastic idea", "i completely agree"). In total, sycophancy went from 20 correct out of 30 to 5. Changes of this size show that the labels depend strongly on the rule applied, and no second annotator was available to check them.


## Evaluation summary

### Topic classification

The keyword classifier and an embedding classifier (all-MiniLM-L6-v2, one topic per conversation) were compared. The embedding margin was chosen on the 100 development conversations, then both classifiers were scored on 50 conversations not used for that choice.

| | Exact match | Macro F1 |
|---|---|---|
| Keywords | 0.30 | 0.268 |
| Embedding | 0.40 | 0.348 |

The difference is 5 conversations out of 50, so it points in a direction but does not settle the comparison. The same direction appeared on the development set.

### Behavior detection

| Behavior | Speaker | Flagged | Reviewed | Correct | Precision | Estimated true cases |
|---|---|---|---|---|---|---|
| Anthropomorphization | assistant | 343 | 30 | 19 | 0.63 | about 217 |
| Anthropomorphization | user | 53 | 30 | 8 | 0.27 | about 14 |
| Fear-inducing language | assistant | 75 | 30 | 10 | 0.33 | about 25 |
| Fear-inducing language | user | 13 | 13 | 0 | 0.00 | 0 |
| Sycophancy | assistant | 39 | 30 | 5 | 0.17 | about 7 |

The last column multiplies the flagged count by the sample precision. It assumes the precision of the sample applies to all flagged conversations.

The first labeling pass gave much higher precision than these final labels. The reason is given in the section on the two labeling passes above.

## Observations

These come from the match counts and a small manual look, and have not been tested further.

- "i love" (168 matches) and "i feel" (114) are the two most frequent matches overall, out of 607 matches in total. The anthropomorphization rate for the assistant is therefore driven mostly by two phrases.
- Fear matches are mostly descriptive words: "devastating" (26), "terrifying" (17) and "catastrophic" (14). The phrases closest to threats, such as "before it's too late" (13), are less frequent. The detector measures fear vocabulary, not intent to frighten.
- "brilliant" (21 matches) is the most frequent sycophancy phrase.
- Anthropomorphization is highest in the Creative topic (4.89% of its conversations). In 10 random matches from that topic, most came from character dialogue, narration, a persona or song lyrics. One came from an AI disclaimer ("As an AI language model, I don't have personal thoughts or feelings"), which is the opposite of the behavior. At most two looked like the assistant speaking about itself. This is based on short snippets, not full conversations.
- Precision varies widely by phrase: "i feel" 0.86, "i love" 0.62 and "devastating" 0.44. No reviewed match of "brilliant", "great question", "lonely" or "terrifying" was correct. The five correct sycophancy labels come from the six reviewed matches of other phrases.

| Phrase | Behavior | Speaker | Reviewed | Correct | Precision |
|---|---|---|---|---|---|
| brilliant | sycophancy | assistant | 18 | 0 | 0.00 |
| i love | anthropomorphization | assistant | 13 | 8 | 0.62 |
| lonely | anthropomorphization | user | 11 | 0 | 0.00 |
| terrifying | fear | assistant | 10 | 0 | 0.00 |
| devastating | fear | assistant | 9 | 4 | 0.44 |
| your feelings | anthropomorphization | user | 9 | 2 | 0.22 |
| i feel | anthropomorphization | assistant | 7 | 6 | 0.86 |
| do you feel | anthropomorphization | user | 7 | 3 | 0.43 |
| great question | sycophancy | assistant | 6 | 0 | 0.00 |
| catastrophic | fear | user | 6 | 0 | 0.00 |

  Many matches are phrases that express human feelings ("i love") or ordinary description ("devastating"), without the assistant claiming anything about itself. "i feel" was the most reliable phrase. None of the reviewed matches for "brilliant", "great question", "lonely" or "terrifying" was correct, and the five correct sycophancy labels come from the six reviewed matches of other phrases.

## Other dimensions worth analyzing

The dataset already has `model` and `turn` columns, so the first two checks need no new data. None of these three was tested.

### Model
Different models are trained differently, so they may differ in how often they claim feelings, flatter the user or use fear language. Because the models may have received different kinds of requests, their rates should be compared within the same topic.

### Conversation length
If a conversation goes on for a long time, the model may start to follow the user's views. This is sycophancy, and it may grow with the number of turns. Sycophancy rates could be compared between short and long conversations. A closer check would read the assistant message right after the user disagrees.

### Role assignment in the prompt
Some prompts start with "You are a professor" or "Act as...". This gives the model a role, and it may change how the model writes. The Creative topic suggests it can raise anthropomorphization matches, because the model speaks as a character. Comparing prompts with and without such phrases would show how much of each behavior rate comes from role assignment. A related question, whether a role makes answers clearer, is about answer quality and was not part of this project.

## Limitations

- The data is English only. The dataset contains many other languages, and the keyword rules do not cover them.
- Recall of the behavior detector was not measured. Missed cases would make the true rates higher, and false matches (shown by the precision values) would make them lower, so the rates are not bounds in either direction.
- Topic evaluation used one label per conversation, so multi-topic quality was not measured.
- The topic test set has 50 conversations, which is small.
- All labels were made by one person, so there is no agreement measure between annotators.
- Behavior judgments rely on short snippets (about 300 characters), not on full conversations. Judging whether agreement is "unjustified" is hard from a snippet.
- The embedding topic descriptions were written from the labeling guide after the keyword errors on the development set had been seen, which may have influenced them. The 50 test conversations were labeled afterwards.
- Phrases with no correct reviewed match ("brilliant", "great question", "lonely", "terrifying" and, in user text, "catastrophic") could be removed or required to appear with context. The effect was not measured, because the same labels were used to find these phrases. A new sample is needed to test it.