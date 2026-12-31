"""Deep Learning, module 5: transformers and large language models. Lesson 13 (dl_m5_l13.py) runs in
the DL environment; lessons 14 and 15 run in the main environment. Holds the course's final quiz."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, F, FIG, EX, Q, lesson, quiz
from dl_m5_l13 import L13

M = ('dl-m5', 'Transformers and Large Language Models')

BPE = '''
from collections import Counter

corpus = {"farmer": 6, "farmers": 4, "farming": 5, "herder": 6, "herders": 3, "herding": 4,
          "trader": 5, "traders": 4, "trading": 3, "market": 4, "markets": 2}
words = {tuple(w) + ("_",): n for w, n in corpus.items()}       # "_" marks the end of a word


def pair_counts(words):
    counts = Counter()
    for symbols, n in words.items():
        for pair in zip(symbols, symbols[1:]):
            counts[pair] += n
    return counts


def apply_merge(symbols, pair):
    out, i = [], 0
    while i < len(symbols):
        if i < len(symbols) - 1 and (symbols[i], symbols[i + 1]) == pair:
            out.append(symbols[i] + symbols[i + 1])
            i += 2
        else:
            out.append(symbols[i])
            i += 1
    return tuple(out)
'''

L14 = lesson(
    'dl-l14', 'Tokens, Probabilities and Text Generation', 'dl-m5',
    objectives=[
        'Explain why language models use subword tokens, and implement byte-pair encoding from scratch',
        'Define the language-modelling loss and perplexity, and compute them for a simple model',
        'Turn a model\'s scores into text with greedy decoding, temperature, top-k and top-p sampling',
        'Explain how tokenisation and decoding choices affect cost, fairness across languages and output quality',
    ],
    prerequisites=['Lessons 2, 11 and 13 of this course'],
    references=[
        ('bpe-paper', 'Neural machine translation of rare words with subword units'),
        ('hf-tokenizers', 'Tokenizers: word, character and subword tokenization'),
        ('nucleus-paper', 'The curious case of neural text degeneration'),
        ('tokenizer-unfairness', 'Language model tokenizers introduce unfairness between languages'),
        ('dl-book', 'Section 12.4: language modeling'),
        ('d2l', 'Language models and perplexity'),
    ],
    blocks=[
        P('''The transformer of lesson 13 read characters. Large language models read tokens: pieces of text chosen so that common
           words are single tokens and rare words split into a few familiar pieces. And where lesson 13 always chose the most likely
           next token, chat assistants sample from the model's probabilities, which is why the same question can get different
           answers. This lesson covers both ends of a language model: how text becomes tokens on the way in, and how probabilities
           become text on the way out, with the loss and perplexity that measure the model in between.'''),
        H('Three ways to cut text'),
        TABLE(['Unit', 'Vocabulary', 'Strengths', 'Weaknesses'], [
            ['characters', 'small: tens to hundreds', 'any text can be written; no unknown words', 'long sequences; the model must learn spelling'],
            ['words', 'huge, and never complete', 'short sequences; units carry meaning', 'unknown words, typos and word forms break it'],
            ['subwords', 'chosen size, typically tens of thousands', 'common words whole, rare words in pieces; nothing unknown', 'pieces may not match meaningful parts of words'],
        ]),
        P('''Subwords combine the advantages. The most widely used method, byte-pair encoding, was adapted for neural translation by
           Rico Sennrich, Barry Haddow and Alexandra Birch in 2016. It starts from single characters and repeatedly merges the most
           frequent adjacent pair of symbols in the training text into a new symbol, until the vocabulary reaches the chosen size.
           Frequent words end up as single tokens, frequent endings such as "ing" and "ers" become tokens of their own, and a word
           never seen in training can still be written as a sequence of known pieces. Production tokenizers run the same algorithm
           on bytes rather than characters, so that any text in any script can be encoded.'''),
        CODE('python', BPE + '''
merges = []
for _ in range(12):
    counts = pair_counts(words)
    best = max(counts, key=counts.get)                  # the most frequent adjacent pair
    merges.append(best)
    words = {apply_merge(symbols, best): n for symbols, n in words.items()}
print("merges in order:", [a + b for a, b in merges])
for symbols in list(words)[:6]:
    print(" ".join(symbols))
''', result='''
            merges in order: ['er', 'ar', 'der', 'far', 'farm', 's_', 'her', 'in', 'ing', 'ing_', 'tr', 'tra']
            farm er _
            farm er s_
            farm ing_
            her der _
            her der s_
            her d ing_
            ''', run=True, chain=True),
        P('''The first merge joins e and r, the most frequent pair in the corpus because it ends farmer, herder and trader and their
           plurals. Later merges build on earlier ones: ar, then far, then farm; in, then ing, then ing followed by the end
           marker. After twelve merges, farmer is three tokens, farm, er and the end marker, and farming is two, farm and ing_.
           Herding comes out as her, d and ing_: the pieces follow frequency, not grammar, and need not match the parts a linguist
           would choose.'''),
        P('''To tokenise new text, apply the learned merges in the order they were learned. Words seen in training come out as they
           did above; unseen words decompose into the pieces the merges built.'''),
        CODE('python', '''
def tokenize(word):
    symbols = tuple(word) + ("_",)
    for pair in merges:
        symbols = apply_merge(symbols, pair)
    return list(symbols)


for word in ["farmed", "traded", "marketing", "camel"]:
    print(f"{word:10}", tokenize(word))
''', result='''
            farmed     ['farm', 'e', 'd', '_']
            traded     ['tra', 'd', 'e', 'd', '_']
            marketing  ['m', 'ar', 'k', 'e', 't', 'ing_']
            camel      ['c', 'a', 'm', 'e', 'l', '_']
            ''', run=True, chain=True),
        P('''Farmed was never seen, but its stem was, so it becomes farm followed by single letters; traded reuses tra, and
           marketing combines ar from market with ing_ from farming. Camel falls apart into single characters, and two of them, c
           and l, never occurred in the training words at all: a real character-level tokenizer would have no symbol for them and
           would have to replace them with an unknown-token marker. That is why production tokenizers start from the 256 possible
           byte values, from which any text in any script can be spelled.'''),
        H('Special tokens and chat formats'),
        P('''Besides pieces of text, a tokenizer's vocabulary contains special tokens that never appear in ordinary text: a marker
           for the beginning of a sequence, one for its end, and, in chat models, markers that separate the system instructions,
           the user's messages and the assistant's replies. A chat model has been fine-tuned on conversations written in exactly
           that format, its chat template, and it generates until it produces the end-of-reply token. Sending text in a different
           format, or tokenizing with a different tokenizer from the one the model was trained with, silently degrades the
           results, which is why libraries ship each model's tokenizer and template together with its weights.'''),
        H('Tokens cost, and not equally'),
        P('''Language models are limited, priced and timed in tokens: the context window holds a fixed number of them, commercial
           services charge per token, and generation takes time per token. A tokenizer is trained on some mix of text, and words in
           languages that were rare in that mix are split into more pieces, as "camel" was above. Aleksandar Petrov and colleagues
           measured this across many languages and found that the same text, translated, can take up to 15 times as many tokens in
           one language as in another, which makes the model slower, more expensive and more
           limited in context for speakers of under-represented languages. For work in Mauritania, where Hassaniya Arabic, Pulaar,
           Soninke, Wolof and French are all in daily use, it is worth measuring the token counts of representative texts in each
           language before choosing a model, and preferring tokenizers trained on multilingual data.'''),
        H('The language-modelling loss and perplexity'),
        P('''A language model assigns a probability to every possible next token given the tokens before it. Its training loss is the
           average negative log probability it gave to the tokens that actually came next, the cross-entropy of lesson 2 applied at
           every position. Perplexity is the exponential of that loss. It has an intuitive reading: a perplexity of 10 means the
           model is, on average, as uncertain as if it were choosing uniformly among 10 tokens. A model that guesses uniformly over
           a vocabulary of V tokens has perplexity exactly V, which makes a useful baseline.'''),
        F(r'\mathcal{L} = -\frac{1}{N}\sum_{t=1}^{N} \log p_\theta(x_t \mid x_{<t}), \qquad \operatorname{PPL} = e^{\mathcal{L}}',
          (r'x_t', 'the token at position t'),
          (r'p_\theta(x_t \mid x_{<t})', 'the probability the model assigns to it, given everything before it'),
          (r'N', 'the number of tokens evaluated')),
        P('''The code builds the simplest possible language model, a character bigram model that predicts each character from the
           previous one using counts, with add-one smoothing so that no probability is zero. It is fitted on one passage of text
           and evaluated on another, and compared with the uniform baseline.'''),
        CODE('python', '''
import math
import numpy as np

train_text = ("the river rises in august and the farmers plant rice along its banks. the herders bring their goats "
              "and camels to the wells before the heat of the day. in the market the traders sell dates, millet and "
              "fish from the coast. when the rains are good the harvest is large and the prices fall.")
test_text = "the farmers sell rice and millet in the market when the harvest is good."
alphabet = sorted(set(train_text + test_text))
pos = {c: i for i, c in enumerate(alphabet)}
counts = np.ones((len(alphabet), len(alphabet)))          # add-one smoothing
for a, b in zip(train_text, train_text[1:]):
    counts[pos[a], pos[b]] += 1
probs = counts / counts.sum(axis=1, keepdims=True)        # row a: distribution of the next character after a


def perplexity(text):
    nll = [-math.log(probs[pos[a], pos[b]]) for a, b in zip(text, text[1:])]
    return math.exp(sum(nll) / len(nll))


print("alphabet size:", len(alphabet))
print(f"bigram model perplexity on new text: {perplexity(test_text):.2f}")
print(f"uniform model perplexity: {len(alphabet)}")
''', result='''
            alphabet size: 25
            bigram model perplexity on new text: 9.97
            uniform model perplexity: 25
            ''', run=True),
        P('''The alphabet has 25 symbols, letters plus the space, comma and full stop, so uniform guessing has a perplexity of 25.
           The bigram model, which knows only the previous character, scores 9.97 on a sentence it has never seen: on average it is
           as uncertain as a choice among about ten characters. A model that predicted every character perfectly would score 1.
           Perplexities can only be compared between models evaluated on the same text with the same tokens: a model whose tokens
           are whole words faces a harder choice at each step, but makes far fewer of them.'''),
        H('From scores to text'),
        P('''At each step the model outputs a score, a logit, for every token in the vocabulary. Greedy decoding takes the highest one,
           as lesson 13 did; that is right for an addition problem with one correct answer, but for open-ended text it tends to
           produce bland and repetitive output, because the single most likely continuation is often a safe, generic one, and
           once a phrase repeats, repeating it again becomes ever more likely. Sampling instead draws the next token at random in
           proportion to its probability. Temperature reshapes those probabilities first: dividing the logits by a temperature
           below one sharpens the distribution towards the top tokens, above one flattens it.'''),
        F(r'p_i = \frac{e^{z_i/\tau}}{\sum_j e^{z_j/\tau}}',
          (r'z_i', 'the logit of token i'),
          (r'\tau', 'the temperature: below 1 sharpens, above 1 flattens, near 0 approaches greedy decoding')),
        CODE('python', '''
import numpy as np

candidates = ["millet", "rice", "dates", "fish", "camels", "umbrellas"]
logits = np.array([2.0, 1.6, 1.0, 0.6, -0.5, -3.0])      # a model's scores for the next word after "they sell"


def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()


for t in (0.5, 1.0, 2.0):
    p = softmax(logits / t)
    entropy = -(p * np.log2(p)).sum()
    print(f"temperature {t}: " + "  ".join(f"{w} {q:.3f}" for w, q in zip(candidates, p)) + f"   entropy {entropy:.2f} bits")
''', result='''
            temperature 0.5: millet 0.605  rice 0.272  dates 0.082  fish 0.037  camels 0.004  umbrellas 0.000   entropy 1.45 bits
            temperature 1.0: millet 0.421  rice 0.282  dates 0.155  fish 0.104  camels 0.035  umbrellas 0.003   entropy 1.99 bits
            temperature 2.0: millet 0.304  rice 0.249  dates 0.184  fish 0.151  camels 0.087  umbrellas 0.025   entropy 2.32 bits
            ''', run=True, chain=True),
        P('''At temperature 1 the model's own probabilities apply: millet 42%, umbrellas 0.3%. At 0.5 the distribution sharpens,
           millet rises to 61% and umbrellas falls to almost nothing; the entropy, the spread of the distribution in bits, drops
           from 1.99 to 1.45. At 2 it flattens: millet falls to 30%, umbrellas rises to 2.5%, and the entropy grows to 2.32 bits.
           The ranking of the words never changes; temperature only sets how strongly the sampler favours the top of it.'''),
        H('Top-k and nucleus sampling'),
        P('''Temperature alone cannot stop a sampler from occasionally choosing a token from the long tail of unlikely, often absurd,
           continuations; over a long text, some such choice becomes almost certain. Top-k sampling keeps only the k most likely
           tokens and renormalises. Nucleus, or top-p, sampling, introduced by Ari Holtzman and colleagues, keeps the smallest set of
           most likely tokens whose probabilities add up to at least p, so the number kept adapts: few when the model is confident,
           more when many continuations are plausible.'''),
        CODE('python', '''
def top_k(p, k):
    keep = np.argsort(p)[::-1][:k]
    q = np.zeros_like(p)
    q[keep] = p[keep]
    return q / q.sum()


def top_p(p, threshold):
    order = np.argsort(p)[::-1]
    cumulative = np.cumsum(p[order])
    keep = order[:np.searchsorted(cumulative, threshold) + 1]   # smallest set reaching the threshold
    q = np.zeros_like(p)
    q[keep] = p[keep]
    return q / q.sum()


p = softmax(logits)
rng = np.random.default_rng(0)
for name, dist in [("full distribution", p), ("top-k, k = 3", top_k(p, 3)), ("top-p, p = 0.9", top_p(p, 0.9))]:
    draws = rng.choice(len(candidates), size=1000, p=dist)
    counts = np.bincount(draws, minlength=len(candidates))
    print(f"{name:18}", "  ".join(f"{w} {c:3d}" for w, c in zip(candidates, counts)))
''', result='''
            full distribution  millet 393  rice 287  dates 181  fish 101  camels  36  umbrellas   2
            top-k, k = 3       millet 521  rice 298  dates 181  fish   0  camels   0  umbrellas   0
            top-p, p = 0.9     millet 446  rice 297  dates 153  fish 104  camels   0  umbrellas   0
            ''', run=True, chain=True),
        P('''In 1,000 draws from the full distribution, umbrellas came up twice and camels 36 times. Top-k with k = 3 keeps millet,
           rice and dates and shares out the remaining probability, so millet's count rises to 521. Top-p with p = 0.9 keeps four
           words, because the three most likely add up to only 0.86 and fish is needed to pass 0.9; camels and umbrellas can no
           longer be drawn. Had the model put 0.95 on a single word, top-p would have kept that word alone, while top-k would still
           have kept three.'''),
        H('Why tokens explain some odd failures'),
        P('''A model sees token numbers, not letters. Asked how many times a letter occurs in a word, it must recall the spelling of
           tokens it has only ever seen as single symbols, which is why language models have long been unreliable at counting
           letters, reversing words and rhyming, tasks a character-level model finds easy. Numbers raise the same issue: depending
           on the tokenizer, 1234 may be one token, two or four, and the split may differ between 1234 and 1235, so the digits of
           a number do not line up consistently for arithmetic. Lesson 13 avoided the problem by giving every digit its own token,
           and several recent tokenizers split numbers into single digits for exactly this reason. When a model fails at
           something that seems trivial, the tokenization is one of the first things to inspect.'''),
        H('Beam search, stopping and repetition'),
        P('''Between greedy decoding and sampling lies beam search, which keeps the k most probable partial sequences at each step
           rather than only one, and returns the most probable complete sequence found. It suits tasks with a narrow range of
           correct outputs, such as translation, but for open-ended text it shares greedy decoding's preference for bland,
           repetitive output, as Holtzman and colleagues documented. Generation also needs a stopping rule: an end-of-sequence
           token, a maximum length, or a stop string such as the full stop of lesson 13's adder. Some systems add a penalty that
           lowers the scores of tokens already generated, to discourage loops, at the risk of also discouraging words that
           legitimately repeat, such as names and technical terms.'''),
        TABLE(['Use', 'Typical decoding'], [
            ['exact answers: arithmetic, code completion, classification, extraction', 'greedy, or temperature near 0'],
            ['factual question answering', 'low temperature, possibly with top-p'],
            ['drafting and brainstorming', 'temperature around 0.7 to 1 with top-p around 0.9'],
            ['evaluation that must be repeatable', 'greedy, or a fixed random seed'],
        ]),
        P('''Lower temperatures make outputs more predictable but do not make them true: a model that has learned a wrong fact states
           it just as confidently at temperature zero. Decoding settings control variety, not accuracy.'''),
        H('Common mistakes'),
        LIST(
            'Comparing perplexities of models with different tokenizers; perplexity per token depends on what a token is.',
            'Assuming a token is a word; token counts, and costs, vary by language and by text.',
            'Using high temperatures for tasks with one correct answer.',
            'Believing temperature zero makes a model factual; it only makes it deterministic.',
            'Forgetting to fix the random seed when sampled outputs must be reproducible for evaluation.',
        ),
        EX('ex1', 'Perplexity from probabilities',
           'Compute the loss and perplexity of a short prediction sequence.',
           '''A model assigned the probabilities 0.5, 0.25, 0.8 and 0.1 to the four tokens that actually came next. Print the average
              negative log probability (natural logarithm) rounded to 4 decimals, then the perplexity rounded to 3.''',
           solution='''
import math

probs = [0.5, 0.25, 0.8, 0.1]
loss = -sum(math.log(p) for p in probs) / len(probs)
print(round(loss, 4))
print(round(math.exp(loss), 3))
''',
           expected='''
            1.1513
            3.162
            ''',
           hint='The loss is the mean of -ln p; the perplexity is e to the power of the loss.',
           hints=['The perplexity equals the reciprocal of the geometric mean of the probabilities.'],
           checks=['math.log(p)', 'math.exp(loss)'],
           starter='''
import math

probs = [0.5, 0.25, 0.8, 0.1]
''',
           explanation='''The negative logarithms are 0.693, 1.386, 0.223 and 2.303; their mean is 1.1513, and e to that power is
              3.162. The single probability of 0.1 contributes exactly half of the total loss: the measure punishes confident
              mistakes, and a probability near zero for the true token makes it explode.'''),
        EX('ex2', 'Top-k filtering',
           'Keep the k most likely tokens and renormalise.',
           '''Given the probabilities [0.4, 0.3, 0.15, 0.1, 0.05], keep the two largest, set the others to zero and renormalise so they
              sum to one. Print the result rounded to 3 decimals as a list.''',
           solution='''
import numpy as np

p = np.array([0.4, 0.3, 0.15, 0.1, 0.05])
keep = np.argsort(p)[::-1][:2]
q = np.zeros_like(p)
q[keep] = p[keep]
q = q / q.sum()
print(q.round(3).tolist())
''',
           expected='''
            [0.571, 0.429, 0.0, 0.0, 0.0]
            ''',
           hint='np.argsort(p)[::-1] lists the indices from most to least likely.',
           hints=['After zeroing, divide by the sum of what is left: 0.7.'],
           checks=['np.argsort(p)[::-1][:2]', 'q / q.sum()'],
           starter='''
import numpy as np

p = np.array([0.4, 0.3, 0.15, 0.1, 0.05])
''',
           explanation='''The two kept tokens had 0.4 and 0.3, together 0.7; dividing by 0.7 gives 0.571 and 0.429, the same ratio
              as before. The tail can no longer be sampled at all.'''),
        SUMMARY(
            'Byte-pair encoding builds subword tokens by repeatedly merging the most frequent adjacent pair.',
            'Token counts differ across languages, which affects cost, speed and context for under-represented languages.',
            'The language-modelling loss is the mean negative log probability; perplexity is its exponential.',
            'Temperature reshapes probabilities; top-k and top-p cut off the unreliable tail.',
            'Decoding controls variety, not truth: low temperature does not make a model factual.',
        ),
    ])

RAG_DOCS = '''
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

documents = [
    "Members deliver rice to the cooperative store on Mondays and Thursdays between 7 and 11 in the morning.",
    "Payments for deliveries are made by mobile money within five working days of the weighing.",
    "The cooperative lends seed to members at planting time; the loan is repaid in rice after the harvest.",
    "Damaged or wet sacks are weighed separately and paid at half the standard rate.",
    "The general assembly meets every year in January to elect the board and approve the accounts.",
    "Members who miss three deliveries in a season must explain the reason to the board.",
]
vectorizer = TfidfVectorizer()
doc_vectors = vectorizer.fit_transform(documents)


def retrieve(question, k=2):
    scores = (doc_vectors @ vectorizer.transform([question]).T).toarray().ravel()   # cosine similarity
    return [int(i) for i in np.argsort(scores)[::-1][:k]]
'''

L15 = lesson(
    'dl-l15', 'Large Language Models in Practice', 'dl-m5',
    objectives=[
        'Describe how a large language model is pretrained, and estimate training compute with the 6ND rule',
        'Explain scaling laws and the compute-optimal balance of parameters and data',
        'Explain instruction tuning, preference tuning and low-rank adaptation, and estimate memory needs',
        'Build a retrieval step for grounded answers, and identify hallucination, evaluation and security risks',
    ],
    prerequisites=['Lessons 13 and 14 of this course'],
    references=[
        ('kaplan-scaling', 'Scaling laws for neural language models'),
        ('chinchilla-paper', 'Training compute-optimal large language models'),
        ('gpt3-paper', 'Language models are few-shot learners'),
        ('instructgpt-paper', 'Training language models to follow instructions with human feedback'),
        ('lora-paper', 'LoRA: low-rank adaptation'),
        ('rag-paper', 'Retrieval-augmented generation'),
        ('hallucination-survey', 'Survey of hallucination in natural language generation'),
        ('lost-middle-paper', 'Lost in the middle'),
        ('owasp-llm', 'Top 10 risks for LLM applications'),
    ],
    blocks=[
        P('''The tiny transformer of lesson 13 and a large language model differ in scale, not in kind. But scale changes what
           matters. The data becomes a large share of the public text on the internet, the training run costs as much as a building,
           and the raw result, a model that continues text, has to be turned into an assistant that follows instructions, admits
           uncertainty and refuses harmful requests. This lesson follows that pipeline, works through the arithmetic of compute and
           memory that governs it, and ends with the practical risks of building on such models: hallucination, weak evaluation and
           insecure applications. No code in this lesson calls a model: everything runs locally in seconds.'''),
        H('Pretraining'),
        P('''Pretraining is lesson 13's next-token prediction applied to trillions of tokens of text and code: web pages, books,
           encyclopaedias, scientific articles and software repositories. Much of the engineering goes into the data: removing
           duplicates, which models otherwise memorise; filtering low-quality and harmful pages; balancing languages and domains;
           and removing benchmark test sets so that later evaluations mean something. The model learns grammar, facts, styles,
           reasoning patterns and the biases of its sources, all as a by-product of predicting the next token. A useful rule of
           thumb from Jared Kaplan and colleagues estimates the training compute: each token costs about 6 floating-point operations
           per parameter, two for the forward pass and four for the backward pass.'''),
        F(r'C \approx 6\,N\,D',
          (r'C', 'training compute in floating-point operations (FLOPs)'),
          (r'N', 'the number of parameters'),
          (r'D', 'the number of training tokens')),
        CODE('python', '''
def training_flops(params, tokens):
    return 6 * params * tokens


tiny = training_flops(102_349, 1500 * 128 * 9)           # lesson 13: 1,500 steps of 128 sequences of 9 tokens
chinchilla = training_flops(70e9, 1.4e12)                 # 70 billion parameters, 1.4 trillion tokens
print(f"lesson 13 adder: {tiny:.2e} FLOPs")
print(f"Chinchilla:      {chinchilla:.2e} FLOPs, {chinchilla / tiny:.1e} times more")
print(f"tokens per parameter: {1.4e12 / 70e9:.0f}")
''', result='''
            lesson 13 adder: 1.06e+12 FLOPs
            Chinchilla:      5.88e+23 FLOPs, 5.5e+11 times more
            tokens per parameter: 20
            ''', run=True),
        P('''Lesson 13's adder needed about 1.06e12 operations, a few minutes of laptop CPU time. Chinchilla needed about 5.9e23,
           more than 500 billion times as much, and its ratio of 20 tokens per parameter is often quoted as a rule of thumb for
           compute-optimal training. The rule counts only the matrix multiplications with the weights; attention adds a cost that
           grows with the context length and matters for long contexts.'''),
        H('Scaling laws'),
        P('''Kaplan and colleagues found in 2020 that a language model's loss falls smoothly, as a power law, as parameters, data and
           compute grow, over many orders of magnitude, so the performance of a large run can be predicted from small ones. In 2022
           Jordan Hoffmann and colleagues at DeepMind revisited the question of how to spend a fixed compute budget and concluded
           that model size and training tokens should be scaled equally: many earlier models were too large for the data they were
           trained on. Their 70-billion-parameter Chinchilla, trained on far more data than earlier models of similar compute,
           outperformed much larger ones. Since then, models intended for wide use are often trained on even more tokens per
           parameter than the compute-optimal ratio, because a smaller model that has seen more data is cheaper to run for every
           user, every day.'''),
        H('The arithmetic of memory'),
        P('''Running a model needs its parameters in memory: four bytes each in 32-bit floats, two in the 16-bit formats used for
           inference, and half a byte or less with 4-bit quantisation, which rounds weights to a few levels at a small cost in
           accuracy. Generation also needs a key-value cache: so as not to recompute attention over the whole context for every new
           token, the model stores every layer's keys and values for every previous token. The code works through both for an
           illustrative 7-billion-parameter model with 32 layers of width 4,096.'''),
        CODE('python', '''
params = 7e9
for name, bytes_per in [("32-bit", 4), ("16-bit", 2), ("4-bit", 0.5)]:
    print(f"weights in {name}: {params * bytes_per / 1e9:5.1f} GB")

layers, width, context = 32, 4096, 8192
kv_cache = 2 * layers * width * context * 2               # keys and values, every layer and token, 2 bytes each
print(f"key-value cache for one sequence of {context} tokens: {kv_cache / 1e9:.1f} GB")
''', result='''
            weights in 32-bit:  28.0 GB
            weights in 16-bit:  14.0 GB
            weights in 4-bit:   3.5 GB
            key-value cache for one sequence of 8192 tokens: 4.3 GB
            ''', run=True),
        P('''Seven billion parameters take 28 GB in 32-bit floats, 14 GB in 16 bits and 3.5 GB at 4 bits: the difference between
           needing a data-centre GPU and fitting on a laptop. The key-value cache for a single sequence of 8,192 tokens adds 4.3 GB
           at 16 bits, almost a third of the 16-bit weights, and it grows with every token of context and every user served at
           the same time. Activations and, for training, gradients and optimiser states come on top.'''),
        H('From text predictor to assistant'),
        P('''A pretrained model continues text: asked a question, it may answer it, or continue with three more questions, as a list
           of questions on a web page would. Two further stages turn it into an assistant. Supervised fine-tuning, or instruction
           tuning, trains it on examples of instructions paired with good responses, written or checked by people. Preference
           tuning then refines it using comparisons: in the method described by Long Ouyang and colleagues for InstructGPT, people
           ranked several responses to the same prompt, a reward model was trained to predict their preferences, and the language
           model was optimised with reinforcement learning to produce responses the reward model scores highly, while staying close
           to its earlier behaviour. They reported that people preferred the outputs of a 1.3-billion-parameter model tuned this way
           to those of the 175-billion-parameter GPT-3. Later methods optimise preferences directly without a separate reward
           model, but the principle is the same: pretraining supplies capability, and tuning shapes how it is used.'''),
        P('''Large models can also adapt without any training. GPT-3's authors showed that a few examples placed in the prompt, the
           input text, let a model perform a new task, an ability called in-context learning. Prompting, with clear instructions,
           examples and the relevant context, is therefore the first thing to try for a new task, before any fine-tuning.'''),
        H('Adapting a model cheaply: LoRA'),
        P('''When prompting is not enough, fine-tuning all the parameters of a large model needs memory for the weights, their
           gradients and Adam's two moments for each: several times the size of the model. Low-rank adaptation, LoRA, introduced
           by Edward Hu and colleagues, freezes the pretrained weights and learns, for selected weight matrices, a correction that
           is the product of two thin matrices. Only those thin matrices are trained, so the number of trainable parameters falls
           by orders of magnitude, and the small adapters for different tasks can be swapped on one shared base model.'''),
        F(r'W\mathbf{x} \;\to\; W\mathbf{x} + B A\,\mathbf{x}, \qquad B \in \mathbb{R}^{d \times r},\; A \in \mathbb{R}^{r \times d},\; r \ll d',
          (r'W', 'a frozen pretrained d by d weight matrix'),
          (r'B, A', 'the trainable low-rank factors'),
          (r'r', 'the rank, often between 4 and 64')),
        CODE('python', '''
d, r = 4096, 8
full = d * d
lora = d * r + r * d
print(f"full matrix: {full:,} parameters; LoRA with rank {r}: {lora:,} ({lora / full:.2%})")
''', result='''
            full matrix: 16,777,216 parameters; LoRA with rank 8: 65,536 (0.39%)
            ''', run=True),
        P('''A rank-8 adapter for one 4,096 by 4,096 matrix trains 65,536 numbers instead of almost 17 million, under half a percent.
           Combined with a 4-bit quantised base model, this lets models of several billion parameters be adapted on a single
           consumer GPU or a free notebook GPU, which puts adaptation to local languages and local tasks within reach of small teams.'''),
        H('Grounding answers with retrieval'),
        P('''A model's knowledge is frozen at training time, and it knows nothing about your organisation's documents. Retrieval-
           augmented generation, described by Patrick Lewis and colleagues in 2020, fetches the passages most relevant to a question
           from a document collection and places them in the prompt, with an instruction to answer from them and to say when they
           do not contain the answer. The retrieval step is ordinary information retrieval, and it can be evaluated on its own. The
           code builds it for a cooperative's rules with TF-IDF vectors and cosine similarity, from scikit-learn, then measures it
           on five questions whose answering passage is known: recall at 2 is the share of questions whose passage is among the two
           retrieved. Finally it prints the prompt for one question. Sending the prompt to a model is left out on purpose: the
           course uses no paid service, and the retrieval step is where most of the engineering lies.'''),
        CODE('python', RAG_DOCS + '''
tests = [("How long does it take to get paid after I deliver rice?", 1),   # (question, passage that answers it)
         ("When are payments for deliveries made?", 1),
         ("What happens if my sacks are wet?", 3),
         ("When does the general assembly meet?", 4),
         ("Can I borrow seed for planting?", 2)]
hits = 0
for question, answer in tests:
    found = retrieve(question)
    hits += answer in found
    print(f"{'hit ' if answer in found else 'MISS'} {question:58} retrieved {found}")
print(f"recall at 2: {hits}/{len(tests)}")

question = tests[2][0]
passages = "\\n".join(f"- {documents[i]}" for i in retrieve(question))
prompt = ("Answer the question using only the passages below. If they do not contain the answer, say so.\\n\\n"
          f"{passages}\\n\\nQuestion: {question}")
print()
print(prompt)
''', result='''
            MISS How long does it take to get paid after I deliver rice?    retrieved [0, 2]
            hit  When are payments for deliveries made?                     retrieved [1, 5]
            hit  What happens if my sacks are wet?                          retrieved [3, 1]
            hit  When does the general assembly meet?                       retrieved [4, 2]
            hit  Can I borrow seed for planting?                            retrieved [2, 1]
            recall at 2: 4/5

            Answer the question using only the passages below. If they do not contain the answer, say so.

            - Damaged or wet sacks are weighed separately and paid at half the standard rate.
            - Payments for deliveries are made by mobile money within five working days of the weighing.

            Question: What happens if my sacks are wet?
            ''', run=True),
        P('''Four of the five questions retrieve the passage that answers them among the top two. The miss is the instructive one:
           to TF-IDF, paid and payments, deliver and deliveries are different strings, so the first question shares no useful word
           with the passage about payments and retrieves the passages about delivery days and seed loans instead. Asked in the
           passage's own words, the same question succeeds. A model given the failed retrieval should, following the instruction,
           say that the passages do not contain the answer; without that instruction it might well invent a payment period. This is
           why retrieval needs its own evaluation set, and why production systems use learned embeddings, which place paid near
           payment, usually combined with keyword search.'''),
        H('Choosing an approach'),
        TABLE(['Approach', 'Use it when', 'Cost'], [
            ['prompting with instructions and examples', 'the model already has the knowledge and ability; always try first', 'lowest'],
            ['retrieval-augmented generation', 'answers depend on documents that are private, changing or too specific for the model', 'moderate: an index and an evaluation set'],
            ['fine-tuning with LoRA', 'the task needs a consistent format, style or skill that prompting cannot reach', 'a GPU and a few thousand good examples'],
            ['full fine-tuning or pretraining', 'a new language or domain is poorly served by every available model', 'very high'],
        ]),
        H('Hallucination'),
        P('''Language models produce fluent text whether or not it is true. Statements that are unsupported by the source or by the
           world, including invented citations, figures and quotations, are called hallucinations. The survey by Ziwei Ji and
           colleagues traces them both to the data, through errors, gaps and mismatches between sources and references, and to
           training and decoding; and nothing in next-token prediction itself checks whether a continuation is true. Retrieval reduces hallucination but does not remove it:
           models can misread or ignore the passages they are given, and Nelson Liu and colleagues found that models use information
           in the middle of a long context less reliably than information at its beginning or end. The practical rules follow:
           ground answers in sources, show those sources to the user, keep a person responsible for consequential decisions, and
           never present model output as verified when it has not been checked.'''),
        H('Evaluation'),
        P('''Public benchmarks measure broad abilities, but their test questions leak into training data over time, and a high score
           says little about performance on your task. Build your own evaluation set from real examples of the task, with reference
           answers or clear grading criteria, before choosing a model or a prompt; keep it out of any training or prompt
           development; and re-run it whenever the model, the prompt or the retrieval changes, exactly as the MLOps course treats
           any model. For open-ended outputs, combine automatic checks, such as whether an answer cites a retrieved passage, with
           human review of a sample, and record disagreements between reviewers as evidence of how hard the task is.'''),
        H('Security and responsible use'),
        P('''Applications built on language models have new weaknesses, catalogued by the OWASP project's list of risks for LLM
           applications. The first is prompt injection: text from a document, a web page or a user that instructs the model to
           ignore its instructions, reveal confidential data or take an action. A model cannot reliably tell instructions from data
           in its input, so an application must not give it powers that would be dangerous if its input were hostile: limit the
           tools and data it can reach, require human confirmation for consequential actions, and validate its outputs as untrusted
           input. Other risks include leaking sensitive information placed in prompts or training data, over-reliance on
           unverified answers, and excessive costs. Responsible use also means respecting the licences of models and data, being
           open with users that they are talking to a machine, and weighing the energy cost of large models against simpler
           methods that may do the job.'''),
        H('Common mistakes'),
        LIST(
            'Fine-tuning before trying careful prompting and retrieval.',
            'Choosing a model by public benchmark scores instead of an evaluation set built from the real task.',
            'Treating retrieved passages as a guarantee that the answer is correct.',
            'Giving a model access to tools or data that would be dangerous if a prompt injection succeeded.',
            'Estimating hardware from parameter counts alone and forgetting the key-value cache and activations.',
        ),
        EX('ex1', 'LoRA parameters for a whole model',
           'Count trainable parameters when adapting several matrices.',
           '''A model has 32 layers. In each layer LoRA with rank 16 is applied to four square projection matrices of size 4096 by 4096.
              Print the number of trainable LoRA parameters in the whole model, then the number of parameters in those 128 frozen
              matrices, then the ratio of the first to the second rounded to 4 decimals.''',
           solution='''
d, r, matrices = 4096, 16, 32 * 4
lora = matrices * (d * r + r * d)
frozen = matrices * d * d
print(lora)
print(frozen)
print(round(lora / frozen, 4))
''',
           expected='''
            16777216
            2147483648
            0.0078
            ''',
           hint='Each adapted matrix gets d * r + r * d trainable parameters.',
           hints=['There are 32 x 4 = 128 adapted matrices.'],
           checks=['d * r + r * d', 'matrices * d * d'],
           starter='''
d, r, matrices = 4096, 16, 32 * 4
''',
           explanation='''Each adapter has 2 x 4096 x 16 = 131,072 parameters, and 128 of them make 16.8 million, under 1% of the 2.1
              billion parameters they adapt. The ratio is simply 2r/d.'''),
        EX('ex2', 'Key-value cache memory',
           'Estimate the memory of the key-value cache.',
           '''A model has 40 layers of width 5120 and stores keys and values in 16-bit floats (2 bytes). Compute the key-value cache for
              one sequence of 4,096 tokens: 2 (keys and values) x layers x width x tokens x bytes. Print it in gigabytes (divide by
              1e9) rounded to 2 decimals, then the size for a batch of 8 such sequences, also rounded to 2.''',
           solution='''
layers, width, tokens, bytes_per = 40, 5120, 4096, 2
cache = 2 * layers * width * tokens * bytes_per
print(round(cache / 1e9, 2))
print(round(8 * cache / 1e9, 2))
''',
           expected='''
            3.36
            26.84
            ''',
           hint='Multiply the five factors together, then divide by 1e9.',
           hints=['The cache grows linearly with both the number of tokens and the batch size.'],
           checks=['2 * layers * width * tokens * bytes_per'],
           starter='''
layers, width, tokens, bytes_per = 40, 5120, 4096, 2
''',
           explanation='''One sequence needs 3.36 GB of cache and a batch of eight almost 27 GB, often more than the weights
              themselves, which is why serving long contexts to many users is expensive and why some models share keys and values
              across attention heads.'''),
        SUMMARY(
            'Pretraining predicts the next token over trillions of tokens; compute is about 6 x parameters x tokens.',
            'Loss falls predictably with scale; compute-optimal training scales parameters and data together.',
            'Instruction and preference tuning turn a text predictor into an assistant; LoRA adapts models cheaply.',
            'Retrieval grounds answers in documents but does not eliminate hallucination; evaluate on your own task.',
            'Treat model inputs and outputs as untrusted, limit what the model can do, and keep people responsible.',
        ),
    ])

LESSONS = [L13, L14, L15]

QUIZ = quiz('dl-m5-quiz', 'Module 5 quiz: transformers and large language models', 'dl-m5', difficulty='Advanced', minutes=12, questions=[
    Q('mcq', 'In a pre-norm transformer block, where is layer normalisation applied?',
      ['After each residual addition', 'To the input of each sub-layer, inside the residual branch', 'Only at the output layer', 'Only to the embeddings'], 1,
      '''Pre-norm computes x + sublayer(LN(x)).''',
      ('preln-paper', 'Pre-LN transformer')),
    Q('scenario', 'A small transformer reaches zero training loss in a few steps on next-token prediction, but generates nonsense. What is the most likely bug?',
      ['The learning rate is too small', 'The causal mask is missing, so each position can see the token it must predict', 'The vocabulary is too small', 'Weight decay is too high'], 1,
      '''Without the mask, the target is visible in the input.''',
      ('attention-paper', 'Section 3.2.3: masking in the decoder')),
    Q('mcq', 'Why does writing the sum backwards make addition easier for a left-to-right model?',
      ['It shortens the sequence', 'Each digit then depends only on digits already seen and the carry just written', 'It reduces the vocabulary', 'It removes the need for attention'], 1,
      '''The units digit comes first, as in written addition.''',
      ('d2l', 'The transformer architecture')),
    Q('code-output', 'What does this print?',
      ['49984', '33088', '16640', '12480'], 1,
      '''64 x 256 + 256 + 256 x 64 + 64 = 33,088: the feed-forward part of a block of width 64.''',
      ('torch-buildmodel', 'Model parameters'),
      code='''
        d = 64
        mlp = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))
        print(sum(p.numel() for p in mlp.parameters()))
        ''', lang='python'),
    Q('mcq', 'What does byte-pair encoding merge at each step?',
      ['The two least frequent characters', 'The most frequent adjacent pair of symbols', 'Words with the same meaning', 'The longest words'], 1,
      '''Merges repeat until the vocabulary reaches the chosen size.''',
      ('bpe-paper', 'Byte pair encoding')),
    Q('mcq', 'A model\'s average negative log probability per token on test text is 2.0. What is its perplexity?',
      ['2.0', 'About 7.39', '20', 'About 0.14'], 1,
      '''Perplexity is e to the power of the loss: e^2 = 7.39.''',
      ('d2l', 'Perplexity')),
    Q('true-false', 'True or false: setting the temperature to zero makes a language model\'s answers factually correct.',
      ['True', 'False'], 1,
      '''It makes them deterministic, not true.''',
      ('nucleus-paper', 'Decoding strategies')),
    Q('scenario', 'Nucleus sampling with p = 0.9 is applied when the model is very confident, giving 0.95 to one token. How many tokens remain?',
      ['One', 'Nine', 'Ten', 'All of them'], 0,
      '''The smallest set reaching 0.9 contains only the top token.''',
      ('nucleus-paper', 'Nucleus sampling')),
    Q('mcq', 'Roughly how much training compute does a 1-billion-parameter model need for 20 billion tokens?',
      ['1.2e20 FLOPs', '2e10 FLOPs', '6e9 FLOPs', '1.2e30 FLOPs'], 0,
      '''6 x 1e9 x 2e10 = 1.2e20.''',
      ('kaplan-scaling', 'Section 2.1: compute estimate')),
    Q('mcq', 'What did the Chinchilla study conclude about a fixed compute budget?',
      ['Spend it all on parameters', 'Scale model size and training tokens in equal proportion', 'Train on as little data as possible', 'Use the largest possible batch'], 1,
      '''Many earlier models were too large for their data.''',
      ('chinchilla-paper', 'Abstract')),
    Q('multiple-answer', '''Which reduce the risk from prompt injection in an LLM application? (1) Limiting the tools and data the model can
       reach (2) Requiring human confirmation for consequential actions (3) Treating model output as untrusted input (4) Raising the
       temperature''',
      ['1, 2 and 3', '4 only', '1 and 4', 'All four'], 0,
      '''Temperature has nothing to do with injection.''',
      ('owasp-llm', 'Prompt injection')),
    Q('scenario', 'A team needs answers grounded in its own policy documents, which change monthly. What is the best first approach?',
      ['Pretrain a model on the documents', 'Retrieval-augmented generation over the current documents, with an evaluation set', 'Raise the temperature', 'Fine-tune once and never update'], 1,
      '''Retrieval uses the current documents without retraining.''',
      ('rag-paper', 'Retrieval-augmented generation')),
])

FINAL = quiz('dl-final', 'Course assessment: Deep Learning and Modern AI Foundations', 'dl-m5', difficulty='Advanced', minutes=35, questions=[
    Q('mcq', 'Why can a single perceptron not learn XOR?',
      ['It has too few epochs', 'XOR is not linearly separable, and a perceptron draws one straight boundary', 'Its learning rate is too small', 'XOR needs negative inputs'], 1,
      '''No single line separates the XOR classes.''',
      ('nielsen-nndl', 'Chapter 1: perceptrons')),
    Q('mcq', 'Why is a stack of linear layers without activations no more powerful than one linear layer?',
      ['It overfits', 'A composition of linear maps is itself a linear map', 'It has no biases', 'It cannot be trained'], 1,
      '''Non-linearities are what give depth its power.''',
      ('dl-book', 'Chapter 6: deep feedforward networks')),
    Q('scenario', 'A gradient check reports a large relative difference between analytic and numerical gradients. What should you suspect first?',
      ['The dataset is too small', 'A bug in the hand-written backward pass', 'The learning rate', 'The random seed'], 1,
      '''Gradient checks exist to catch backpropagation bugs.''',
      ('cs231n-backprop', 'Backpropagation intuitions')),
    Q('mcq', 'For a loss surface with condition number 100, what limits plain gradient descent?',
      ['Nothing', 'The steep direction caps the step size while the gentle direction sets the pace', 'The number of parameters', 'The batch size'], 1,
      '''Convergence slows as the condition number grows.''',
      ('dl-book', 'Section 8.2: ill-conditioning')),
    Q('mcq', 'What does Adam do that momentum alone does not?',
      ['Uses a running mean of gradients', 'Scales each parameter\'s step by a running estimate of its gradient magnitude', 'Removes the need for a learning rate', 'Applies weight decay automatically'], 1,
      '''Adam combines momentum with per-parameter adaptive scaling.''',
      ('adam-paper', 'Algorithm 1')),
    Q('code-output', 'What does this print?',
      ['tensor(2.)', 'tensor(4.)', 'tensor(6.)', 'None'], 2,
      '''Gradients accumulate across backward calls: 2 + 2 + 2.''',
      ('torch-autograd', 'Gradients accumulate'),
      code='''
        w = torch.tensor(1.0, requires_grad=True)
        for _ in range(3):
            (2 * w).backward()
        print(w.grad)
        ''', lang='python'),
    Q('scenario', 'Training loss reaches zero while validation loss rises after epoch 10. Which is the most direct remedy?',
      ['Train for more epochs', 'Keep the weights from the epoch with the lowest validation loss', 'Remove the validation set', 'Increase the learning rate'], 1,
      '''Early stopping uses exactly that checkpoint.''',
      ('dl-book', 'Section 7.8: early stopping')),
    Q('mcq', 'Why does He initialisation scale weights by the square root of 2 / fan_in for ReLU networks?',
      ['To keep weights positive', 'To keep activation variance constant across layers despite ReLU zeroing about half its inputs', 'To speed up the GPU', 'To make training deterministic'], 1,
      '''Without the factor 2, the signal halves in variance at every layer.''',
      ('he-2015', 'Forward propagation case')),
    Q('mcq', 'How many parameters does a 3 by 3 convolution from 3 to 32 channels with biases have?',
      ['288', '896', '864', '9,248'], 1,
      '''32 x (3 x 9 + 1) = 896.''',
      ('cs231n-cnn', 'Convolutional layer')),
    Q('scenario', 'A CNN is accurate on centred digits but fails when they are shifted by two pixels. What helps most directly?',
      ['Training with randomly shifted images', 'Removing convolutions', 'Standardising each pixel separately', 'Fewer epochs'], 0,
      '''Augmentation teaches the variation the model must ignore.''',
      ('d2l', 'Image augmentation')),
    Q('mcq', 'What makes residual networks trainable at great depth?',
      ['More dropout', 'The identity shortcut, which passes signals and gradients around each block', 'Smaller kernels', 'Larger batches'], 1,
      '''The gradient through y = x + F(x) includes the identity.''',
      ('resnet-paper', 'Deep residual learning')),
    Q('scenario', 'Transfer learning from a small source task fails to beat training from scratch on a tiny network. What is the best interpretation?',
      ['Transfer learning never works', 'The conditions that favour transfer, a large network and large varied pretraining data, are absent', 'The seed was wrong', 'The test set is broken'], 1,
      '''Transfer is a hypothesis to test against a from-scratch baseline.''',
      ('cs231n-transfer', 'When and how to fine-tune')),
    Q('mcq', 'What lets an LSTM carry information and gradients across many time steps?',
      ['A wider hidden state', 'A cell state updated additively, controlled by gates', 'Convolution over time', 'Dropout'], 1,
      '''With the forget gate open, the cell passes information through unchanged.''',
      ('olah-lstm', 'The core idea behind LSTMs')),
    Q('mcq', 'In scaled dot-product attention, what are the attention weights for one query?',
      ['The values themselves', 'A softmax over the query\'s scaled dot products with every key', 'The keys normalised to unit length', 'A causal mask'], 1,
      '''The weights then average the values.''',
      ('attention-paper', 'Section 3.2.1')),
    Q('true-false', 'True or false: without positional information, self-attention treats its input as an unordered set.',
      ['True', 'False'], 0,
      '''Shuffling inputs only shuffles outputs.''',
      ('attention-paper', 'Section 3.5')),
    Q('mcq', 'What does LoRA train when adapting a large model?',
      ['All parameters at a low learning rate', 'Small low-rank matrices added to frozen weights', 'Only the embedding layer', 'A new tokenizer'], 1,
      '''The pretrained weights stay frozen.''',
      ('lora-paper', 'Abstract')),
    Q('scenario', 'A retrieval-augmented assistant still states a wrong payment deadline. Which response is most appropriate?',
      ['Assume retrieval guarantees correctness', 'Check what was retrieved and how it was used, add the case to the evaluation set, and show sources to users', 'Raise the temperature', 'Remove retrieval'], 1,
      '''Retrieval reduces hallucination but does not eliminate it.''',
      ('hallucination-survey', 'Mitigation methods')),
    Q('multiple-answer', '''Which are sound practices for building on large language models? (1) Evaluate on examples from your own task
       (2) Limit what the model can do if its input were hostile (3) Measure token counts for the languages your users write in
       (4) Present unverified outputs as facts''',
      ['1, 2 and 3', '4 only', '1 and 4', 'All four'], 0,
      '''Unverified outputs must never be presented as verified.''',
      ('owasp-llm', 'Overreliance and excessive agency')),
])
