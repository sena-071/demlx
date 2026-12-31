"""Deep Learning, lesson 13 (module 5): a transformer built from scratch and trained on a CPU.
Runs in the DL environment (PyTorch on CPU). Imported by dl_m5."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, F, FIG, EX, lesson

DATA = '''
import math
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F

torch.set_num_threads(4)
chars = "0123456789+=."                       # the whole vocabulary: 13 tokens
stoi = {c: i for i, c in enumerate(chars)}


def problem(a, b, reverse=True):
    """'07+45=' followed by the three-digit sum, written backwards when reverse=True, then a full stop."""
    answer = str(a + b).zfill(3)
    return f"{a:02d}+{b:02d}=" + (answer[::-1] if reverse else answer) + "."


pairs = [(a, b) for a in range(100) for b in range(100)]
np.random.default_rng(0).shuffle(pairs)
train_pairs, test_pairs = pairs[:8000], pairs[8000:]     # 2,000 sums the model never sees in training
'''

MODEL = '''
class CausalSelfAttention(nn.Module):
    def __init__(self, d_model, heads):
        super().__init__()
        self.heads, self.d_head = heads, d_model // heads
        self.qkv = nn.Linear(d_model, 3 * d_model)           # queries, keys and values in one projection
        self.proj = nn.Linear(d_model, d_model)              # mixes the heads back together
        self.last_weights = None

    def forward(self, x):
        B, T, D = x.shape
        q, k, v = self.qkv(x).split(D, dim=2)
        q, k, v = (t.view(B, T, self.heads, self.d_head).transpose(1, 2) for t in (q, k, v))   # (B, heads, T, d_head)
        scores = q @ k.transpose(-2, -1) / math.sqrt(self.d_head)
        future = torch.triu(torch.ones(T, T, dtype=torch.bool), diagonal=1)
        weights = torch.softmax(scores.masked_fill(future, float("-inf")), dim=-1)
        self.last_weights = weights.detach()
        return self.proj((weights @ v).transpose(1, 2).reshape(B, T, D))


class Block(nn.Module):
    def __init__(self, d_model, heads):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(d_model), nn.LayerNorm(d_model)
        self.attn = CausalSelfAttention(d_model, heads)
        self.mlp = nn.Sequential(nn.Linear(d_model, 4 * d_model), nn.GELU(), nn.Linear(4 * d_model, d_model))

    def forward(self, x):
        x = x + self.attn(self.ln1(x))                       # residual around attention (pre-norm)
        return x + self.mlp(self.ln2(x))                     # residual around the feed-forward layer


class TinyGPT(nn.Module):
    def __init__(self, vocab, context, d_model=64, heads=4, layers=2):
        super().__init__()
        self.token = nn.Embedding(vocab, d_model)
        self.position = nn.Embedding(context, d_model)       # learned position vectors
        self.blocks = nn.Sequential(*[Block(d_model, heads) for _ in range(layers)])
        self.norm = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, vocab)                # a score for every possible next token

    def forward(self, idx):
        x = self.token(idx) + self.position(torch.arange(idx.shape[1]))
        return self.head(self.norm(self.blocks(x)))
'''

TRAIN = '''
def train_adder(reverse, steps=1500, seed=0, report=250):
    data = torch.tensor([[stoi[c] for c in problem(a, b, reverse)] for a, b in train_pairs])   # (8000, 10)
    inputs, targets = data[:, :-1], data[:, 1:].clone()
    targets[:, :5] = -100                                    # learn only the answer: ignore the question tokens
    torch.manual_seed(seed)
    model = TinyGPT(len(chars), context=9)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01)
    warmup = 100                                             # lesson 4: linear warm-up, then cosine decay
    schedule = torch.optim.lr_scheduler.LambdaLR(optimizer, lambda s: min(1.0, (s + 1) / warmup)
                                                 * 0.5 * (1 + math.cos(math.pi * min(s, steps) / steps)))
    generator = torch.Generator().manual_seed(seed)
    for step in range(1, steps + 1):
        rows = torch.randint(0, len(inputs), (128,), generator=generator)
        logits = model(inputs[rows])
        loss = F.cross_entropy(logits.reshape(-1, len(chars)), targets[rows].reshape(-1), ignore_index=-100)
        optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        schedule.step()
        if report and step % report == 0:
            print(f"step {step:4d}  loss {loss.item():.4f}")
    return model.eval()


@torch.no_grad()
def complete(model, prompts, new_tokens=4):
    """Greedy decoding: repeatedly append the most likely next token."""
    idx = torch.tensor([[stoi[c] for c in p] for p in prompts])
    for _ in range(new_tokens):
        idx = torch.cat([idx, model(idx)[:, -1].argmax(dim=-1, keepdim=True)], dim=1)
    return ["".join(chars[i] for i in row) for row in idx.tolist()]


def test_accuracy(model, reverse):
    outputs = complete(model, [problem(a, b, reverse)[:6] for a, b in test_pairs])
    answers = [o[6:9][::-1] if reverse else o[6:9] for o in outputs]
    return np.mean([ans == str(a + b).zfill(3) for ans, (a, b) in zip(answers, test_pairs)])
'''

L13 = lesson(
    'dl-l13', 'The Transformer, Built and Trained', 'dl-m5',
    objectives=[
        'Assemble a decoder-only transformer from attention, feed-forward layers, residual connections and layer normalisation',
        'Count a transformer\'s parameters by component and explain where they go',
        'Train a small transformer with next-token prediction, warm-up, cosine decay and gradient clipping',
        'Evaluate generalisation on held-out problems and explain how the data format affects learning',
    ],
    prerequisites=['Lessons 4, 5, 6 and 12 of this course'],
    references=[
        ('attention-paper', 'Section 3: model architecture'),
        ('preln-paper', 'Pre-LN transformers'),
        ('d2l', 'The transformer architecture'),
        ('torch-transformer-layer', 'TransformerEncoderLayer and norm_first'),
        ('gpt3-paper', 'Section 2: model and architectures'),
    ],
    blocks=[
        P('''Every large language model is, at its core, the network this lesson builds: a stack of identical blocks, each combining
           causal self-attention with a small feed-forward network, wrapped in residual connections and layer normalisation, with
           an embedding layer at the bottom and a linear layer at the top that scores every possible next token. The differences
           between this lesson's model and a production model are of scale, tens of millions of times more parameters and data,
           and of engineering, not of kind. To keep training within a minute or two on a CPU, the model learns a small, exact task:
           adding two-digit numbers, written as text. Because the task has right answers, we can measure precisely whether the
           model has learned the algorithm or merely memorised its examples.'''),
        H('The task, as text'),
        P('''Each example is a string such as 07+45=250. : two two-digit numbers, a plus sign, an equals sign, the sum written with
           three digits, and a full stop. In this first version the sum is written backwards, 052 as 250, for a reason the lesson
           returns to. The vocabulary has 13 tokens, the ten digits and three symbols. Of the 10,000 possible problems, 8,000 are
           used for training and 2,000 are held out: if the model answers those correctly, it has learned to add, not to recall.'''),
        CODE('python', DATA + '''
print(problem(7, 45), problem(7, 45, reverse=False))
print("training problems:", len(train_pairs), " held-out problems:", len(test_pairs), " vocabulary:", len(chars))
''', result='''
            07+45=250. 07+45=052.
            training problems: 8000  held-out problems: 2000  vocabulary: 13
            ''', run=True, chain=True, env='DL'),
        H('The architecture'),
        P('''The model has three parts. The embedding layers turn each token into a vector of 64 numbers and add a learned vector for
           its position, since attention by itself ignores order, as lesson 12 showed. Two transformer blocks then refine those
           vectors. Each block applies layer normalisation, causal multi-head self-attention with four heads, and a residual
           addition; then layer normalisation, a feed-forward network that widens each vector to 256 numbers and back, and another
           residual addition. Placing the normalisation before each sub-layer, the pre-norm arrangement, trains more stably than the
           original transformer's post-norm and is what GPT-style models use. Finally, a layer normalisation and a linear layer turn
           each position's vector into 13 scores, one per possible next token.'''),
        F(r'\mathbf{x} \leftarrow \mathbf{x} + \operatorname{MHA}(\operatorname{LN}(\mathbf{x})), \qquad \mathbf{x} \leftarrow \mathbf{x} + \operatorname{FFN}(\operatorname{LN}(\mathbf{x})), \qquad \operatorname{FFN}(\mathbf{z}) = W_2\, \operatorname{GELU}(W_1 \mathbf{z} + \mathbf{b}_1) + \mathbf{b}_2',
          (r'\operatorname{MHA}', 'causal multi-head self-attention'),
          (r'\operatorname{LN}', 'layer normalisation'),
          (r'W_1, W_2', 'the feed-forward weights, widening to 4 x d_model and back')),
        P('''The attention module computes queries, keys and values for all heads with a single linear layer, splits them into heads,
           applies the scaled, causally masked attention of lesson 12, and recombines the heads with an output projection. It also
           keeps a copy of its attention weights so that we can inspect them after training.'''),
        CODE('python', MODEL + '''
model = TinyGPT(len(chars), context=9)
groups = {"embeddings": [model.token, model.position], "attention": [b.attn for b in model.blocks],
          "feed-forward": [b.mlp for b in model.blocks], "norms and output": [model.norm, model.head] + [b.ln1 for b in model.blocks] + [b.ln2 for b in model.blocks]}
for name, modules in groups.items():
    print(f"{name:17} {sum(p.numel() for m in modules for p in m.parameters()):6d}")
print(f"{'total':17} {sum(p.numel() for p in model.parameters()):6d}")
''', result='''
            embeddings          1408
            attention          33280
            feed-forward       66176
            norms and output    1485
            total             102349
            ''', run=True, chain=True, env='DL'),
        P('''The model has 102,349 parameters. About two thirds, 66,176, are in the feed-forward networks and about a third, 33,280,
           in attention; the embeddings hold only 1,408, because the vocabulary has 13 tokens and the context 9 positions, and the
           normalisation and output layers the remaining 1,485. In large language models a vocabulary of tens of thousands of
           tokens makes the embedding matrix much larger, but the feed-forward layers still hold most of the parameters.'''),
        H('Two checks before training'),
        P('''Two inexpensive checks catch the bugs that most often waste a transformer training run. The first tests the causal mask:
           changing the tokens at later positions must leave the outputs at earlier positions exactly as they were, because each
           position may only look backwards. If the mask is missing or built the wrong way round, the model can read the token it is
           asked to predict, the training loss collapses towards zero and the model learns nothing it can use when generating. The
           second compares the loss of the untrained model with that of uniform guessing, ln 13 for a vocabulary of 13 tokens, as
           in lesson 6's sanity checks: a freshly initialised network should be close to uniform, and a much larger value points
           to a scaling or initialisation problem.'''),
        CODE('python', '''
torch.manual_seed(0)
model = TinyGPT(len(chars), context=9)
x = torch.tensor([[stoi[c] for c in problem(7, 45)[:9]]])        # "07+45=250"
changed = x.clone()
changed[0, 6:] = stoi["0"]                                      # alter only the last three tokens
with torch.no_grad():
    before, after = model(x), model(changed)
print("outputs at positions 0 to 5 unchanged:", torch.allclose(before[0, :6], after[0, :6]))
print("outputs at positions 6 to 8 changed:  ", not torch.allclose(before[0, 6:], after[0, 6:]))

batch = torch.tensor([[stoi[c] for c in problem(a, b)] for a, b in train_pairs[:256]])
with torch.no_grad():
    logits = model(batch[:, :-1])
loss = F.cross_entropy(logits.reshape(-1, len(chars)), batch[:, 1:].reshape(-1))
print(f"loss before training: {loss.item():.3f}   uniform guessing: ln 13 = {math.log(13):.3f}")
''', result='''
            outputs at positions 0 to 5 unchanged: True
            outputs at positions 6 to 8 changed:   True
            loss before training: 2.670   uniform guessing: ln 13 = 2.565
            ''', run=True, chain=True, leaf=True, env='DL'),
        P('''Altering the last three tokens leaves the outputs at positions 0 to 5 exactly as they were and changes those at
           positions 6 to 8: the mask works. The untrained model's loss, 2.670, is close to the 2.565 of uniform guessing, a
           healthy starting point.'''),
        H('Training: next-token prediction'),
        P('''A language model is trained to predict each token from the ones before it. The input is the string without its last token
           and the target is the string shifted one place to the left, so one forward pass yields a prediction, and a loss, at
           every position at once: the causal mask guarantees that each prediction sees only earlier tokens. Here, predicting the
           digits of the question is impossible, since they are random, so those positions are excluded from the loss with the
           ignore_index of cross-entropy, and the model is trained only on the answer. The optimiser is AdamW with a linear warm-up
           over 100 steps followed by cosine decay, the recipe of lesson 4, and gradients are clipped at norm 1. After training,
           the model answers each held-out question by greedy decoding: it appends its most likely next token four times.'''),
        CODE('python', TRAIN + '''
reversed_model = train_adder(reverse=True)
print("held-out accuracy, answers written backwards:", test_accuracy(reversed_model, reverse=True))
for line in complete(reversed_model, ["07+45=", "99+99=", "50+50="]):
    print(line, "->", line[6:9][::-1])
''', result='''
            step  250  loss 1.1496
            step  500  loss 0.1756
            step  750  loss 0.0149
            step 1000  loss 0.0052
            step 1250  loss 0.0044
            step 1500  loss 0.0042
            held-out accuracy, answers written backwards: 1.0
            07+45=250. -> 052
            99+99=891. -> 198
            50+50=001. -> 100
            ''', run=True, chain=True, env='DL'),
        P('''The loss falls from 1.15 at step 250 to 0.0042 at step 1,500, and the model answers all 2,000 held-out problems
           correctly: it has learned to add two-digit numbers, not to recall the 8,000 it was trained on. The completions show the
           answers as the model writes them, backwards and followed by the full stop that ends an answer: 250 for 52, 891 for 198
           and 001 for 100.'''),
        H('Why the order of the digits matters'),
        P('''People add from the rightmost digit, carrying to the left. A language model writes from left to right. If the sum is
           written in the usual order, the model must produce the hundreds digit first, which depends on carries from the digits it
           has not yet written; it has to do the whole addition internally before emitting anything. Written backwards, the first
           digit to produce is the units digit, which depends only on the two units digits of the question; the tens digit then
           depends on the tens digits and on a carry the model has just written itself. The text format turns the problem into a
           sequence of easy steps. The code trains an identical model for the same number of steps on the usual order.'''),
        CODE('python', '''
normal_model = train_adder(reverse=False)
print("held-out accuracy, answers in the usual order:", test_accuracy(normal_model, reverse=False))
''', result='''
            step  250  loss 0.7676
            step  500  loss 0.5368
            step  750  loss 0.4279
            step 1000  loss 0.3569
            step 1250  loss 0.3075
            step 1500  loss 0.2930
            held-out accuracy, answers in the usual order: 0.659
            ''', run=True, chain=True, leaf=True, env='DL'),
        P('''Trained for the same 1,500 steps, the model that writes sums in the usual order ends with a loss of 0.29, still falling
           when training stopped, and answers only 65.9% of the held-out problems correctly, against 100% for the reversed format.
           The architecture, the data and the training budget were identical; only the order in which the answer is written
           changed. How a problem is written down can matter as much as the model that learns it, a point that returns with large
           language models, whose answers depend heavily on how a question is posed.'''),
        H('Looking inside'),
        P('''Each attention module kept its weights from the last forward pass. The code runs the reversed model on one held-out
           problem and plots, for each head of the second block, how strongly each position attends to each earlier position. The
           rows that matter are those of the last four input positions, the equals sign and the first three answer digits, from
           which the answer digits and the full stop are predicted.'''),
        CODE('python', '''
import matplotlib.pyplot as plt

example = problem(*test_pairs[0])
with torch.no_grad():
    reversed_model(torch.tensor([[stoi[c] for c in example[:9]]]))   # one forward pass on the first 9 tokens
weights = reversed_model.blocks[1].attn.last_weights[0]       # (heads, 9, 9)
labels = list(example[:9])
fig, axes = plt.subplots(1, 4, figsize=(12, 3.4))
for h, ax in enumerate(axes):
    ax.imshow(weights[h].numpy(), cmap="Blues", vmin=0, vmax=1)
    ax.set(title=f"head {h + 1}", xticks=range(9), yticks=range(9), xticklabels=labels, yticklabels=labels)
    ax.tick_params(labelsize=8)
    ax.grid(False)
fig.suptitle(f"Second-block attention on {example}: row = position predicting the next token, column = position attended to", fontsize=10)
''', result='', run=True, chain=True, leaf=True, figure='dl-gpt-attention', env='DL'),
        FIG('dl-gpt-attention', 'Four heat maps, one per attention head of the second block, each a lower-triangular grid over the tokens 3, 5, plus, 4, 5, equals, 0, 8, 0, with darker cells for stronger attention. In the row of the equals sign, heads 2 and 3 concentrate on the 5 of 35 and head 4 on the 5 of 45. In the next row, head 3 concentrates on the 3 of 35 and head 1 on the 4 of 45, while heads 2 and 4 concentrate on the 0 the model has just written.',
            '''Attention of the four heads in the second block of the trained adder, on the held-out problem 35 + 45, written 35+45=080.'''),
        P('''Only the rows from the equals sign onwards matter: the model was trained to predict the answer alone, so the rows for the
           question digits were never trained to predict anything. In the row of the equals sign, where the model predicts the
           units digit, heads 2 and 3 attend almost entirely to the 5 of 35 and head 4 to the 5 of 45, the two digits whose sum
           gives the units digit. In the next row, where it predicts the tens digit, head 3 looks at the 3 of 35 and head 1 at the 4
           of 45, while heads 2 and 4 look at the digit the model has just written. Without being told how to add, the model has
           learned to route the right digits to the right answer position, leaving the arithmetic to the feed-forward layers.
           Patterns like these are suggestive rather than proof: lesson 12's caution about reading attention as explanation
           applies here too.'''),
        H('What the model has not learned'),
        P('''The held-out accuracy shows that the model adds two-digit numbers it has never seen. It does not show that it has learned
           addition in general. The model cannot even read a three-digit problem: its table of position vectors has exactly nine
           rows, one for each position it was trained on. Models with other position schemes can accept longer inputs, but
           generalising to inputs longer than those seen in training is a well-known weakness of transformers and an active
           research topic. The general lesson applies to every model in this course: a test set measures performance on the
           distribution it was drawn from, and claims beyond that distribution need their own evidence.'''),
        H('Encoders, decoders and both'),
        P('''The model in this lesson is a decoder-only transformer: causal attention, trained to predict the next token, the design
           of the GPT family and of most chat models. The original transformer of 2017 had two halves, an encoder that read the
           source sentence with unmasked attention and a decoder that generated the translation, consulting the encoder through
           cross-attention. Encoder-only models such as BERT drop the decoder: with no causal mask, every position sees the whole
           input, which suits understanding tasks such as classification and search, and they are trained by hiding some tokens and
           predicting them. Encoder-decoder models remain common for translation and summarisation. All three share the block of
           this lesson; they differ in the mask and in the training objective.'''),
        H('What the feed-forward layers do'),
        P('''Attention moves information between positions; the feed-forward network then processes each position on its own, the
           same small network applied independently everywhere. It holds two thirds of each block's parameters, and studies of
           trained language models suggest that much of what a model knows is stored there, with attention deciding which
           information to gather and the feed-forward layers transforming it. In this lesson's adder, attention must fetch the right
           digits of the question to each answer position, and the feed-forward layers must turn two digits and a carry into a sum
           digit and a new carry.'''),
        H('From this model to a large language model'),
        TABLE(['', 'This lesson', 'A large open language model (order of magnitude)'], [
            ['vocabulary', '13 characters', 'tens of thousands to over a hundred thousand subword tokens'],
            ['context', '9 tokens', 'thousands to hundreds of thousands of tokens'],
            ['width and depth', '64 wide, 2 blocks', 'thousands wide, dozens of blocks'],
            ['parameters', 'about 100 thousand', 'billions to hundreds of billions'],
            ['training data', '8,000 sums', 'trillions of tokens of text and code'],
            ['training compute', 'a minute on a CPU', 'weeks on thousands of GPUs'],
        ]),
        P('''The architecture survives the change of scale with modest refinements: rotary position embeddings instead of learned
           ones, variants of layer normalisation and of the feed-forward activation, attention that shares keys and values across
           heads to save memory, and very careful engineering of parallel training. Lesson 14 replaces characters with subword
           tokens and examines how text is generated; lesson 15 covers what changes when the data is a large share of the written
           internet and the goal is a useful, safe assistant.'''),
        H('Common mistakes'),
        LIST(
            'Forgetting the causal mask, so the model sees the token it must predict and training loss falls to zero for nothing.',
            'Shifting inputs and targets by the wrong amount, training the model to copy the current token.',
            'Evaluating on problems that were in the training set, which measures memory rather than generalisation.',
            'Leaving out warm-up and clipping, then seeing early training diverge.',
            'Assuming the model generalises beyond what it was trained on: this one has never seen three-digit numbers.',
        ),
        EX('ex1', 'Inputs and targets',
           'Build the shifted training pair for next-token prediction.',
           '''For the training string "12+34=640." (the reversed sum of 46), build the input string (all characters but the last) and
              the target string (all characters but the first). Print both, then the list of (input character, target character)
              pairs at positions 5 to 8, which are the positions the model is trained on.''',
           solution='''
text = "12+34=640."
inputs, targets = text[:-1], text[1:]
print(inputs)
print(targets)
print(list(zip(inputs, targets))[5:9])
''',
           expected='''
            12+34=640
            2+34=640.
            [('=', '6'), ('6', '4'), ('4', '0'), ('0', '.')]
            ''',
           hint='Slicing with [:-1] drops the last character and [1:] drops the first.',
           hints=['Pair the two strings position by position with zip.'],
           checks=['text[:-1]', 'text[1:]'],
           starter='''
text = "12+34=640."
''',
           explanation='''At each position the target is the next character. From the equals sign onwards the targets are the answer
              digits and the full stop: those four predictions are the ones the loss counts.'''),
        EX('ex2', "Count a block's parameters",
           'Work out where a transformer block\'s parameters go.',
           '''For a pre-norm transformer block of width d = 64 with a combined query-key-value projection (d to 3d, with biases), an
              output projection (d to d, with biases), a feed-forward network (d to 4d to d, with biases) and two layer norms (a scale
              and a shift of size d each), compute the parameters of the attention part, the feed-forward part and the norms. Print
              the three numbers as a list, then their total.''',
           solution='''
d = 64
attention = (d * 3 * d + 3 * d) + (d * d + d)
feed_forward = (d * 4 * d + 4 * d) + (4 * d * d + d)
norms = 2 * (2 * d)
print([attention, feed_forward, norms])
print(attention + feed_forward + norms)
''',
           expected='''
            [16640, 33088, 256]
            49984
            ''',
           hint='A linear layer from m to n with biases has m * n + n parameters.',
           hints=['The feed-forward network has two linear layers: d to 4d and 4d to d.'],
           checks=['d * 3 * d + 3 * d', '4 * d * d + d'],
           starter='''
d = 64
''',
           explanation='''The feed-forward network holds about two thirds of the block's parameters and attention one third, the
              usual proportion in transformers: 8d squared against 4d squared, plus biases. The norms are negligible.'''),
        SUMMARY(
            'A decoder-only transformer is embeddings, a stack of pre-norm blocks of attention and feed-forward layers, and an output layer.',
            'Next-token prediction trains every position at once; the causal mask keeps each prediction honest.',
            'Warm-up, cosine decay and clipping make training stable; held-out problems test real generalisation.',
            'The format of the text changes how hard the task is to learn, which is why answer order matters for addition.',
            'Large language models use the same architecture at vastly greater scale.',
        ),
    ])
