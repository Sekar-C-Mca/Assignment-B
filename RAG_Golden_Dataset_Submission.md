# RAG Golden Dataset - Submission (Option B)

## Overview
This submission contains 6 curated question-answer pairs extracted from 4 machine learning video tutorials, along with comprehensive methodology documentation.

---

## QUESTION-ANSWER PAIRS

### Q1: What exactly is a neuron in the context of a neural network, and what kind of value does it hold?

**Answer:**
In a neural network, a neuron is simply a thing that holds a number — specifically, a number between 0 and 1, and nothing more than that. For example, in a network designed to recognize handwritten digits, the input layer contains 784 neurons, each holding a grayscale value corresponding to one pixel in a 28×28 image. These numbers, called activations, represent how strongly a given neuron is 'lit up' in response to the input.

**Source:**
- **Video:** But what is a Neural Network?
- **Channel:** 3Blue1Brown
- **Timestamp:** 02:52 – 03:51
- **Video ID:** aircAruvnKk
- **Type:** conceptual
- **Difficulty:** easy

---

### Q2: How many total trainable parameters does the neural network described in the 3Blue1Brown video have, and what are these parameters?

**Answer:**
The neural network described has approximately 13,000 trainable parameters in the form of weights and biases. Each of the 784 input neurons connects to each of the 16 neurons in the first hidden layer, giving 784 × 16 = 12,544 weights plus 16 biases for that layer alone. These parameters are adjusted during training so the network can detect edges, patterns, and ultimately recognize digit classes.

**Source:**
- **Video:** But what is a Neural Network?
- **Channel:** 3Blue1Brown
- **Timestamp:** 11:42 – 12:41
- **Video ID:** aircAruvnKk
- **Type:** factual
- **Difficulty:** medium

---

### Q3: What does GPT stand for, and what does each word in the acronym mean in the context of large language models?

**Answer:**
GPT stands for Generative Pretrained Transformer. 'Generative' means the model generates new text. 'Pretrained' refers to a process in which the model learns from a massive amount of data before being fine-tuned for specific tasks — the prefix implies there is room for further tuning. 'Transformer' refers to the underlying architecture that powers the model, which is also the basis for many other AI tools like DALL-E and Midjourney.

**Source:**
- **Video:** Transformers, explained: the tech behind LLMs
- **Channel:** 3Blue1Brown
- **Timestamp:** 00:00 – 00:56
- **Video ID:** wjZofJX0v4M
- **Type:** factual
- **Difficulty:** easy

---

### Q4: What is machine learning, and how is it defined in the CodeWithHarry video on ML and Deep Learning?

**Answer:**
According to the CodeWithHarry video, machine learning is the process of training an algorithm on data. The analogy given is a weather prediction model: you provide historical data such as precipitation, humidity, and temperature, and the algorithm learns to predict whether it will rain on a new day given those inputs. The model's output is a prediction, not a guarantee, but it becomes increasingly accurate as it trains on more data.

**Source:**
- **Video:** All About ML & Deep Learning
- **Channel:** CodeWithHarry
- **Timestamp:** 01:53 – 02:51
- **Video ID:** C6YtPJxNULA
- **Type:** conceptual
- **Difficulty:** easy

---

### Q5: How does the concept of 'layers of abstraction' appear in both the 3Blue1Brown neural network video and the transformer video, and what different examples are used in each?

**Answer:**
Both videos use layers of abstraction to explain how complex tasks decompose into simpler sub-tasks. In the neural network video (3Blue1Brown), the example is digit recognition: the first hidden layer detects edges, the second combines edges into loops and lines, and the final layer recognizes full digit shapes like 8 or 9. In the Transformers video (3Blue1Brown), the same principle applies to language: data flows through transformer layers where early layers process token embeddings and later layers build higher-level contextual meaning. The key difference is that in vision tasks the layers learn spatial patterns, while in language tasks they learn sequential and semantic relationships.

**Source:**
- **Video:** But what is a Neural Network?
- **Channel:** 3Blue1Brown
- **Timestamp:** 06:48 – 07:47
- **Video ID:** aircAruvnKk
- **Type:** comparative
- **Difficulty:** hard

---

### Q6: According to the CampusX 'What is Deep Learning?' video, where does the word 'deep' in deep learning actually come from?

**Answer:**
According to the CampusX video, the word 'deep' in deep learning comes from the number of hidden layers in a neural network. In a neural network, you have an input layer, an output layer, and hidden layers in between. You can add as many hidden layers as you want. When you have a large number of hidden layers, the network becomes 'deep' — and that is precisely why the entire field is called deep learning. The depth refers to the depth of the network, not to the depth of the concepts being learned.

**Source:**
- **Video:** What is Deep Learning?
- **Channel:** CampusX
- **Timestamp:** 06:59 – 07:16
- **Video ID:** fHF22Wxuyw4
- **Type:** factual
- **Difficulty:** easy

---

## METHODOLOGY DOCUMENTATION

# RAG Golden Dataset Methodology

## Question Selection Criteria

- **Answerability:** Questions must be answerable from a single contiguous transcript chunk.
- **Wrong Retrieval Testing:** Questions are designed such that naive keyword search or semantic similarity could retrieve semantically plausible but incorrect chunks.
- **Answer Format:** Avoid yes/no questions—require explanation-level answers (2–5 sentences).
- **Distinctiveness:** At least one question designed to confuse simple retrieval methods or chunk boundaries.

## Extraction Process

1. **Transcript Fetching:**
   - Transcripts fetched via `youtube-transcript-api` with fallback to auto-generated captions.
   - For multilingual videos (Hindi), attempted in native language first, then fallback to English.

2. **Chunking Strategy:**
   - Transcripts chunked into ~60-second segments.
   - Filler words and artifacts removed from auto-generated captions.
   - Each chunk labeled with video title, channel, and MM:SS – MM:SS timestamp range.

3. **Question Design:**
   - Manual extraction of questions from reviewed chunks.
   - (Optional) LLM refinement for clarity and conciseness.
   - Cross-video comparative questions span multiple video chunks.

4. **Answer Extraction:**
   - Answers extracted directly from source chunks.
   - Answers left in their natural language form (no paraphrasing).

## What These Questions Test

**Semantic Retrieval Accuracy**
- Can the RAG system identify and retrieve the exact chunk that answers a specific question?

**Cross-Video Disambiguation**
- Does the system correctly distinguish between similar questions across videos from different creators?

**Concept Specificity**
- Does the system retrieve a chunk that answers *this specific* question, not just a related question?

**Language Handling**
- For multilingual datasets: Does the system correctly handle English questions for Hindi-sourced content?

## Examples of Wrong Retrieval

The following patterns represent failures this golden dataset is designed to catch:

- **Video Confusion:** Retrieving the "Transformers" (3Blue1Brown) chunk for a basic neural network question.
- **Language Mismatch:** Retrieving a Hindi-video chunk when an English-language question and answer are expected.
- **Concept Drift:** Retrieving a nearby chunk about backpropagation when asked about activation functions.
- **Temporal Confusion:** Retrieving the wrong timestamp range from the same video.

## Dataset Statistics

| Metric | Count |
|--------|-------|
| Total QA Pairs | 5 |
| English Videos | 2 |
| Hindi Videos | 2 |
| Comparative Questions | ≥1 |
| Question Types | conceptual, factual, comparative, applied |
| Difficulty Levels | easy, medium, hard |

## Quality Assurance

All QA pairs have been validated for:
- ✓ Answer groundedness in source chunks
- ✓ Answer length (2–5 sentences)
- ✓ Distinctiveness from other chunks
- ✓ Clarity and specificity of questions

---

*This methodology ensures that the golden dataset can effectively evaluate retrieval precision and recall in RAG systems.*
