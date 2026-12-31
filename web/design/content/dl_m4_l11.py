"""Deep Learning, lesson 11 (module 4): embeddings. The corpus is generated in NumPy; training runs in
the DL environment (PyTorch on CPU). Imported by dl_m4."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, F, FIG, EX, lesson

CORPUS = '''
import numpy as np

rng = np.random.default_rng(0)
animals = ["camel", "goat", "sheep", "cow"]
crops = ["millet", "rice", "dates", "sorghum"]
towns = ["nouakchott", "rosso", "kaedi", "atar"]
templates = ["the herder leads the {a} to the well", "the farmer grows {c} near {t}", "the trader sells {c} in {t}",
             "the herder sells a {a} in {t}", "a {a} drinks at the well", "the family eats {c} at home",
             "the bus goes from {t} to {t2}"]
sentences = []
for _ in range(3000):
    template = templates[rng.integers(len(templates))]
    t, t2 = rng.choice(towns, size=2, replace=False)
    sentences.append(template.format(a=rng.choice(animals), c=rng.choice(crops), t=t, t2=t2).split())

vocab = sorted({word for sentence in sentences for word in sentence})
index = {word: i for i, word in enumerate(vocab)}
pairs = [(index[s[i]], index[s[j]])                       # (centre word, context word) within 2 positions
         for s in sentences for i in range(len(s))
         for j in range(max(0, i - 2), min(len(s), i + 3)) if j != i]
'''

L11 = lesson(
    'dl-l11', 'Embeddings: Words as Vectors', 'dl-m4',
    objectives=[
        'Explain why one-hot vectors cannot express similarity and how dense embeddings can',
        'Build skip-gram training pairs from a corpus and train word embeddings in PyTorch',
        'Measure similarity with cosine similarity and visualise embeddings with a projection',
        'Recognise what embeddings learn from data, including its biases, and how contextual embeddings differ',
    ],
    prerequisites=['Lessons 2 and 5 of this course'],
    references=[
        ('word2vec-paper', 'Efficient estimation of word representations in vector space'),
        ('word2vec-negsampling', 'Distributed representations of words and phrases: negative sampling'),
        ('torch-embedding', 'nn.Embedding'),
        ('bolukbasi-2016', 'Bias in word embeddings'),
        ('d2l', 'Natural language processing: pretraining word2vec'),
    ],
    blocks=[
        P('''Neural networks compute with numbers, so every word, product code, village name or user has to become a vector before a
           network can use it. The obvious encoding, a one-hot vector with a single 1 in the position of the word, treats every
           word as equally different from every other. An embedding instead gives each item a short dense vector of learned
           numbers, and training arranges these vectors so that items used in similar ways end up close together. Embeddings are
           the first layer of every language model, and they are just as useful for categorical features in tabular models, where
           they replace one-hot columns with a handful of learned numbers. This lesson trains word embeddings from scratch on a small
           generated corpus and examines what they learn.'''),
        H('One-hot vectors and their limits'),
        P('''With a vocabulary of V words, a one-hot vector has V entries. Its dot product with any other word's vector is zero, so
           the encoding says nothing about which words resemble each other: "camel" is exactly as far from "goat" as from "rice".
           It also grows with the vocabulary, which for real languages means tens of thousands of entries, almost all zero. A dense
           embedding of, say, 16 or 300 numbers per word is compact and can place related words near each other. Multiplying a
           one-hot vector by a matrix simply selects one row of the matrix, which is why an embedding layer is implemented as a
           lookup table rather than a multiplication.'''),
        F(r'\mathbf{e}_w = E^{\top}\mathbf{x}_w = E[w], \qquad \cos(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u}\cdot\mathbf{v}}{\lVert\mathbf{u}\rVert\,\lVert\mathbf{v}\rVert}',
          (r'\mathbf{x}_w', 'the one-hot vector of word w'),
          (r'E', 'the embedding matrix, one row per word'),
          (r'\cos(\mathbf{u}, \mathbf{v})', 'cosine similarity, from -1 to 1, which ignores vector length')),
        H('A corpus with structure'),
        P('''Embeddings are learned from the distributional hypothesis: words that appear in similar contexts have similar meanings.
           To see the effect clearly, the corpus here is generated from seven sentence templates about herders, farmers, traders and
           travel, filled at random with one of four animals, four crops and four towns. Nothing tells the model which words are
           animals; it can only notice that camel, goat, sheep and cow appear in the same slots. The skip-gram method of Tomas
           Mikolov and colleagues turns the corpus into pairs: each word is paired with every word within two positions of it, and
           the model will learn to predict the context word from the centre word.'''),
        CODE('python', CORPUS + '''
print("vocabulary:", len(vocab), "words;", len(sentences), "sentences;", len(pairs), "training pairs")
print(" ".join(sentences[0]))
print([(vocab[c], vocab[o]) for c, o in pairs[:4]])
''', result='''
            vocabulary: 32 words; 3000 sentences; 61040 training pairs
            the family eats millet at home
            [('the', 'family'), ('the', 'eats'), ('family', 'the'), ('family', 'eats')]
            ''', run=True, chain=True),
        P('''The corpus has 32 distinct words and yields 61,040 training pairs from 3,000 sentences. The first sentence and its first
           pairs show the window at work: "the" at the start is paired with the two words after it, and "family" with the word
           before it and the words after it.'''),
        H('Training skip-gram embeddings'),
        P('''The model is as small as a network can be: an embedding layer that maps the centre word to a 16-number vector, and a linear
           layer that maps that vector to a score for every word in the vocabulary, trained with cross-entropy to predict the context
           word. The only way to predict well is to give words with similar contexts similar vectors. With a real vocabulary of a
           hundred thousand words, computing a score for every word at every step is too expensive, and word2vec replaces the full
           softmax with negative sampling, which contrasts the true context word with a few random ones; here the vocabulary is
           small enough for the full version.'''),
        CODE('python', '''
import torch
from torch import nn

pair_tensor = torch.tensor(pairs)
torch.manual_seed(0)
embedding = nn.Embedding(len(vocab), 16)
output = nn.Linear(16, len(vocab))
optimizer = torch.optim.Adam(list(embedding.parameters()) + list(output.parameters()), lr=1e-2)
loss_fn = nn.CrossEntropyLoss()
generator = torch.Generator().manual_seed(0)
for epoch in range(5):
    perm = torch.randperm(len(pair_tensor), generator=generator)
    total = 0.0
    for start in range(0, len(perm), 512):
        batch = pair_tensor[perm[start:start + 512]]
        optimizer.zero_grad()
        loss = loss_fn(output(embedding(batch[:, 0])), batch[:, 1])
        loss.backward()
        optimizer.step()
        total += loss.item() * len(batch)
    print(f"epoch {epoch + 1}: loss {total / len(pair_tensor):.4f}")
''', result='''
            epoch 1: loss 2.6344
            epoch 2: loss 2.2028
            epoch 3: loss 2.1631
            epoch 4: loss 2.1543
            epoch 5: loss 2.1515
            ''', run=True, chain=True, env='DL'),
        P('''The loss falls from 2.63 to 2.15 and levels off; guessing uniformly among the 32 words would score ln 32 = 3.47. It
           cannot approach zero, because a centre word such as "the" is followed by many different words, so the best possible
           prediction is a spread of probabilities, not a certainty. The useful product of training is not the predictions but the
           embedding matrix.'''),
        H('What the embeddings learned'),
        P('''The test is to look up the nearest neighbours of a few words by cosine similarity, ignoring the word itself. If the
           distributional hypothesis holds, animals should sit near animals, crops near crops and towns near towns, although the
           model was never told those categories exist.'''),
        CODE('python', '''
vectors = embedding.weight.detach()
unit = vectors / vectors.norm(dim=1, keepdim=True)
for word in ["camel", "millet", "rosso", "herder"]:
    similarity = unit @ unit[index[word]]
    nearest = similarity.argsort(descending=True)[1:4]
    print(f"{word:7}", [(vocab[i], round(similarity[i].item(), 2)) for i in nearest])
''', result='''
            camel   [('cow', 0.87), ('goat', 0.7), ('sheep', 0.68)]
            millet  [('sorghum', 0.89), ('rice', 0.84), ('dates', 0.63)]
            rosso   [('nouakchott', 0.71), ('atar', 0.53), ('kaedi', 0.49)]
            herder  [('goat', 0.51), ('drinks', 0.5), ('cow', 0.48)]
            ''', run=True, chain=True, env='DL'),
        P('''The categories emerge without ever being named. The nearest neighbours of camel are cow, goat and sheep, with cosine
           similarities from 0.68 to 0.87; those of millet are sorghum, rice and dates; those of rosso are the other three towns.
           Herder is less clear-cut: its neighbours, goat, drinks and cow, are words from the sentences it appears in and from
           sentences about animals, a reminder that embeddings capture association in context, not definitions. Trained on real text,
           the same method learns far richer structure, and also absorbs whatever associations, fair or unfair, that text
           contains, as a later section shows.'''),
        CODE('python', '''
import matplotlib.pyplot as plt

groups = [("animals", animals, "#0072B2", "o"), ("crops", crops, "#D55E00", "s"), ("towns", towns, "#009E73", "^")]
rows = [index[w] for _, words, _, _ in groups for w in words]
chosen = vectors.numpy()[rows]
centred = chosen - chosen.mean(axis=0)
_, _, components = np.linalg.svd(centred, full_matrices=False)
xy = centred @ components[:2].T                          # PCA of the 12 category words onto two directions
fig, ax = plt.subplots(figsize=(7, 5))
for g, (name, words, color, marker) in enumerate(groups):
    points = xy[4 * g:4 * g + 4]
    ax.scatter(points[:, 0], points[:, 1], color=color, marker=marker, s=90, label=name)
    for word, (px, py) in zip(words, points):
        ax.annotate(word, (px, py), xytext=(6, 5), textcoords="offset points", fontsize=9, color="#1F2937")
ax.set(xlabel="first principal component", ylabel="second principal component",
       title="Embeddings of the animal, crop and town words, projected to two dimensions")
ax.legend(loc="best")
''', result='', run=True, chain=True, leaf=True, figure='dl-embeddings-pca', env='DL'),
        FIG('dl-embeddings-pca', 'A scatter plot of twelve labelled points in three well-separated clusters. Four blue circles for the animals camel, cow, sheep and goat sit together at the upper right. Four vermilion squares for the crops rice, dates, sorghum and millet sit together at the lower right. Four green triangles for the towns atar, kaedi, nouakchott and rosso sit together on the left.',
            '''Projected onto their two main directions, the embeddings of the twelve category words fall into three groups that the model was never told about.'''),
        H('Negative sampling'),
        P('''The full softmax computes a score for every word in the vocabulary for every training pair, which is wasteful when the
           vocabulary has a million entries. Negative sampling replaces the one large classification with several small ones: for
           each true pair of centre word and context word, the model should give a high score; for k words drawn at random from the
           vocabulary, the negatives, it should give a low score. Each is a logistic regression on the dot product of two vectors,
           so a training step touches only k + 1 output vectors instead of all of them.'''),
        F(r'\log \sigma\left(\mathbf{u}_o^{\top}\mathbf{v}_c\right) + \sum_{i=1}^{k} \log \sigma\left(-\mathbf{u}_{n_i}^{\top}\mathbf{v}_c\right)',
          (r'\mathbf{v}_c', 'the embedding of the centre word'),
          (r'\mathbf{u}_o', 'the output vector of the true context word'),
          (r'\mathbf{u}_{n_i}', 'the output vectors of k randomly drawn negative words'),
          (r'\sigma', 'the logistic sigmoid; the objective is maximised')),
        H('Choosing the size'),
        P('''How many numbers should an embedding have? Enough to separate the distinctions the task needs, few enough to be learned
           from the data available. Word2vec models commonly used a few hundred dimensions for vocabularies of millions of words;
           large language models use thousands. For a categorical feature with a few dozen values, four to sixteen dimensions is a
           typical start, and the size is a hyperparameter to tune on validation data like any other. Too large an embedding for
           too little data lets each category's vector memorise its few examples, the overfitting of module 2 in a new form.'''),
        H('Embedding layers in practice'),
        P('''nn.Embedding(V, d) holds a V by d matrix and returns the rows for a tensor of integer indices, of any shape. It is the
           first layer of every language model, where V is the number of tokens and d the model width, and the same layer encodes
           any categorical variable in a tabular network: a district, a product, a day of the week. Embeddings learned for one task
           can be reused for another, the same transfer idea as lesson 9. An embedding for a category seen only a few times will be
           poorly trained, so rare categories are often grouped into one shared "other" index, the same precaution as for one-hot
           encoding.'''),
        H('An example from tabular data'),
        P('''Suppose a cooperative wants to forecast weekly deliveries from 60 villages, and the village is one of the features. One-hot
           encoding adds 60 columns, and the model learns each village's effect separately from that village's records alone. An
           embedding of size 8 gives each village eight learned numbers instead: villages that behave alike, perhaps because they
           share a river channel or a market day, are pushed towards similar vectors, so a village with few records borrows
           strength from similar ones. The learned vectors are also a by-product worth inspecting: their nearest neighbours show
           which villages the model treats as alike, which can confirm local knowledge or reveal a data problem. Gradient-boosted
           trees with target encoding remain strong competitors for such data, so the embedding approach should be tested against
           them rather than assumed to be better.'''),
        H('Analogies, and their limits'),
        P('''Word2vec became famous for analogies: the vector of "king" minus "man" plus "woman" lands near "queen". Such arithmetic
           works when the training data contains consistent parallel relationships, and it makes a vivid demonstration, but it is
           less reliable than the examples suggest: published results usually exclude the input words from the answers, and many
           analogies fail. Treat embeddings as a useful geometry of usage, not as a store of meaning.'''),
        H('Embeddings learn the data, biases included'),
        P('''Because embeddings encode how words are used, they also encode the associations in the text they were trained on. Tolga
           Bolukbasi and colleagues showed in 2016 that embeddings trained on news articles placed occupations along a gender
           direction, associating some professions with men and others with women, and that these associations carried into
           systems built on the embeddings. Any model trained on human text or human decisions inherits such patterns. The
           practical responses are to measure them, for example with sets of word pairs that should be treated alike, to choose
           and document training data with care, and to test downstream systems for unequal outcomes, as the fairness lessons of
           the machine learning courses describe.'''),
        H('Beyond whole words'),
        P('''A vocabulary of whole words cannot cover every word a model will meet: new names, misspellings, words from other
           languages, and the many forms of a single word in languages rich in prefixes and suffixes, such as Arabic. Modern systems
           therefore split text into subword units, frequent words staying whole and rare ones breaking into common pieces, using
           the byte-pair encoding algorithm that lesson 14 builds from scratch. The embedding layer then holds one vector per
           subword unit rather than per word, and any text, however unusual, can be represented.'''),
        H('From static to contextual embeddings'),
        P('''A word2vec embedding gives each word one vector, whatever the sentence. But "bank" in "the bank of the Senegal River" and
           "the bank approved the loan" means two different things. Contextual models, starting with ELMo and BERT and continuing
           with every modern language model, compute a different vector for each occurrence of a word from the words around it,
           using the attention mechanism of lesson 12. The static embedding layer survives as their first layer, a starting point
           that the attention layers then refine using context.'''),
        H('Common mistakes'),
        LIST(
            'Comparing embeddings by Euclidean distance when their lengths vary; cosine similarity is usually more meaningful.',
            'Trusting the neighbours of rare words, whose vectors received few updates.',
            'Reading analogies or clusters as facts about meaning rather than patterns of usage in one corpus.',
            'Using embeddings trained on one kind of text, such as news, for a very different domain without checking.',
            'Ignoring the social biases embeddings absorb from their training text.',
        ),
        EX('ex1', 'Cosine similarity',
           'Implement cosine similarity and compare it with the dot product.',
           '''For u = [1, 2, 2], v = [2, 4, 4] and w = [2, -1, 0], print the cosine similarity of u with v and of u with w, each
              rounded to 3 decimals, then the dot product of u and v.''',
           solution='''
import numpy as np


def cosine(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


u, v, w = np.array([1.0, 2.0, 2.0]), np.array([2.0, 4.0, 4.0]), np.array([2.0, -1.0, 0.0])
print(round(cosine(u, v), 3))
print(round(cosine(u, w), 3))
print(float(u @ v))
''',
           expected='''
            1.0
            0.0
            18.0
            ''',
           hint='Divide the dot product by the product of the two norms.',
           hints=['v is u scaled by 2, so they point in the same direction.', 'u and w are perpendicular.'],
           checks=['np.linalg.norm(a) * np.linalg.norm(b)'],
           starter='''
import numpy as np
''',
           explanation='''v points the same way as u, so their cosine is 1 even though v is twice as long, while their dot product,
              18, depends on length. u and w are perpendicular: cosine 0. Cosine similarity compares directions only.'''),
        EX('ex2', 'Skip-gram pairs',
           'Generate the training pairs of skip-gram.',
           '''For the sentence "the goat drinks at the well" and a window of 1, list every (centre, context) pair in which the context
              word is immediately before or after the centre word, in order of the centre word. Print the number of pairs, then the
              first three pairs.''',
           solution='''
words = "the goat drinks at the well".split()
pairs = [(words[i], words[j]) for i in range(len(words))
         for j in range(max(0, i - 1), min(len(words), i + 2)) if j != i]
print(len(pairs))
print(pairs[:3])
''',
           expected='''
            10
            [('the', 'goat'), ('goat', 'the'), ('goat', 'drinks')]
            ''',
           hint='For centre position i, the context positions run from i - 1 to i + 1, excluding i.',
           hints=['Clip the range at the start and end of the sentence with max and min.'],
           checks=['max(0, i - 1)', 'min(len(words), i + 2)'],
           starter='''
words = "the goat drinks at the well".split()
''',
           explanation='''Six words give 2 pairs each in the middle and 1 at each end: 4 x 2 + 2 = 10. With a window of 2, as in the
              lesson, each word would have up to four context words.'''),
        SUMMARY(
            'One-hot vectors make all words equally different; dense embeddings can place similar words close together.',
            'Skip-gram learns embeddings by predicting nearby words; words in similar contexts get similar vectors.',
            'Cosine similarity compares directions; PCA gives a rough two-dimensional view.',
            'nn.Embedding is a trainable lookup table, used for words and for any categorical feature.',
            'Embeddings absorb the associations, including biases, of their training text; contextual models refine them per sentence.',
        ),
    ])
