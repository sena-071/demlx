"""Deep Learning, module 4: sequences, embeddings and attention. NumPy examples run in the main
environment; PyTorch examples in the DL environment, picked with DEMLX_PY_DL. Lesson 11 is in dl_m4_l11.py."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, F, FIG, EX, Q, lesson, quiz
from dl_m4_l11 import L11

M = ('dl-m4', 'Sequences, Embeddings and Attention')

RNN_NP = '''
import numpy as np

rng = np.random.default_rng(0)
n_in, n_hidden = 4, 3
W_x = rng.normal(0, 0.5, size=(n_hidden, n_in))
W_h = rng.normal(0, 0.5, size=(n_hidden, n_hidden))
b = np.zeros(n_hidden)


def rnn_forward(xs):
    """Run the recurrence over a sequence and return the hidden state after every step."""
    h = np.zeros(n_hidden)
    states = []
    for x in xs:
        h = np.tanh(W_x @ x + W_h @ h + b)       # the same weights at every step
        states.append(h)
    return np.array(states)
'''

MEMORY = '''
import torch
from torch import nn

torch.set_num_threads(4)


def make_sequences(n, length, vocab=8, seed=0):
    """Random symbol sequences; the label is the first symbol, which must be remembered to the end."""
    g = torch.Generator().manual_seed(seed)
    x = torch.randint(0, vocab, (n, length), generator=g)
    return x, x[:, 0].clone()


class SequenceClassifier(nn.Module):
    def __init__(self, kind, vocab=8, hidden=32, open_forget_gate=False):
        super().__init__()
        self.embed = nn.Embedding(vocab, 16)
        self.rnn = {"RNN": nn.RNN, "GRU": nn.GRU, "LSTM": nn.LSTM}[kind](16, hidden, batch_first=True)
        if open_forget_gate:                         # LSTM only: start the forget gate mostly open
            with torch.no_grad():
                for name, p in self.rnn.named_parameters():
                    if "bias" in name:
                        p[hidden:2 * hidden].fill_(1.0)   # PyTorch orders the gate biases input, forget, cell, output
        self.out = nn.Linear(hidden, vocab)

    def forward(self, x):
        states, _ = self.rnn(self.embed(x))
        return self.out(states[:, -1])               # classify from the last hidden state only


def memory_accuracy(kind, length, open_forget_gate=False, epochs=40, seed=0):
    x_train, y_train = make_sequences(2000, length, seed=1)
    x_val, y_val = make_sequences(500, length, seed=2)
    torch.manual_seed(seed)
    model = SequenceClassifier(kind, open_forget_gate=open_forget_gate)
    optimizer = torch.optim.Adam(model.parameters(), lr=3e-3)
    loss_fn = nn.CrossEntropyLoss()
    generator = torch.Generator().manual_seed(seed)
    for epoch in range(epochs):
        perm = torch.randperm(2000, generator=generator)
        for start in range(0, 2000, 64):
            rows = perm[start:start + 64]
            optimizer.zero_grad()
            loss_fn(model(x_train[rows]), y_train[rows]).backward()
            nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
    with torch.no_grad():
        return (model(x_val).argmax(dim=1) == y_val).float().mean().item()
'''

L10 = lesson(
    'dl-l10', 'Recurrent Networks and Their Gradients', 'dl-m4',
    objectives=[
        'Implement a recurrent network\'s forward pass and explain how it shares weights across time',
        'Explain backpropagation through time and show why gradients vanish or explode over long sequences',
        'Apply gradient clipping, and describe how LSTM and GRU gates preserve information',
        'Compare RNN, GRU and LSTM layers in PyTorch on a task that needs long memory',
    ],
    prerequisites=['Lessons 1 to 6 of this course'],
    references=[
        ('dl-book', 'Chapter 10: sequence modeling, recurrent and recursive nets'),
        ('pascanu-2013', 'On the difficulty of training recurrent neural networks'),
        ('olah-lstm', 'Understanding LSTM networks'),
        ('cho-2014', 'RNN encoder-decoder and the gated recurrent unit'),
        ('torch-lstm', 'LSTM: inputs, outputs and parameters'),
        ('torch-clip-grad', 'clip_grad_norm_'),
        ('jozefowicz-2015', 'An empirical exploration of recurrent network architectures'),
    ],
    blocks=[
        P('''Much of the world's data arrives in order: words in a sentence, readings from a rain gauge every hour, the daily sales
           of a cooperative, the transactions of a mobile-money account. The networks so far take a fixed-size input and treat its
           parts as an unordered set of features. Recurrent networks were the first deep learning answer to sequences of any
           length: they read one element at a time and carry a hidden state, a running summary of everything read so far. This
           lesson builds one in NumPy, shows why training them over long sequences is hard, and measures how the gated variants,
           the LSTM and GRU, overcome that. Module 5's transformers have since replaced recurrent networks for language, but the
           problems they solved, and the gradient arguments behind them, explain why transformers look the way they do.'''),
        H('The recurrence'),
        P('''At each step t, a recurrent layer combines the current input with its previous hidden state through the same weight
           matrices, applies a non-linearity and produces a new hidden state. Because the weights are shared across steps, the
           layer has the same number of parameters whether the sequence has five elements or five thousand, much as a
           convolutional kernel is shared across positions. The final hidden state, or the whole sequence of states, feeds a
           classifier or a regression head.'''),
        F(r'\mathbf{h}_t = \tanh\left(W_x \mathbf{x}_t + W_h \mathbf{h}_{t-1} + \mathbf{b}\right), \qquad \mathbf{h}_0 = \mathbf{0}',
          (r'\mathbf{x}_t', 'the input at step t'),
          (r'\mathbf{h}_t', 'the hidden state after step t'),
          (r'W_x, W_h, \mathbf{b}', 'the input weights, recurrent weights and bias, shared by every step')),
        CODE('python', RNN_NP + '''
xs = rng.normal(size=(5, n_in))                  # a sequence of 5 inputs with 4 features each
states = rnn_forward(xs)
print(states.round(3))
print("parameters:", W_x.size + W_h.size + b.size)
print("same final state when the order is reversed:", np.allclose(states[-1], rnn_forward(xs[::-1])[-1]))
''', result='''
            [[ 0.282  0.169 -0.15 ]
             [-0.475 -0.802  0.702]
             [ 0.205 -0.17   0.062]
             [-0.158 -0.219 -0.463]
             [ 0.69   0.632 -0.785]]
            parameters: 24
            same final state when the order is reversed: False
            ''', run=True, chain=True),
        P('''Five inputs produce five hidden states of three values each, from 24 parameters that would serve a sequence of any
           length. Reversing the sequence changes the final state: unlike a sum or an average, the recurrence depends on order,
           which is the point.'''),
        H('Shapes of sequence problems'),
        P('''Recurrent networks handle several kinds of problem with the same layer. In a many-to-one problem, such as classifying the
           sentiment of a review or flagging a suspicious sequence of transactions, only the final hidden state feeds the output. In
           a many-to-many problem of equal length, such as tagging each word with its part of speech or labelling each hour of a
           sensor stream, every hidden state feeds an output. In a sequence-to-sequence problem, such as translation, an encoder
           network reads the input and a decoder network generates an output of different length, one element at a time, each
           conditioned on what it has produced so far. During training the decoder is usually given the correct previous element
           rather than its own guess, a practice called teacher forcing, which speeds learning but means the model never practises
           recovering from its own mistakes.'''),
        H('Backpropagation through time'),
        P('''To train a recurrent network, unroll it: draw one copy of the layer per step, each passing its hidden state to the next,
           and the result is an ordinary deep network whose layers happen to share weights. Backpropagation through this unrolled
           graph is called backpropagation through time. The gradient of a loss at the last step with respect to an early hidden
           state passes back through every step in between, and each step multiplies it by that step's Jacobian: the recurrent
           weights, transposed, scaled by the derivative of tanh.'''),
        F(r'\frac{\partial \mathbf{h}_T}{\partial \mathbf{h}_1} = \prod_{t=2}^{T} \operatorname{diag}\left(1 - \mathbf{h}_t^2\right) W_h',
          (r'\operatorname{diag}(1 - \mathbf{h}_t^2)', 'the derivative of tanh at step t, never larger than 1'),
          (r'W_h', 'the recurrent weights, applied once per step')),
        P('''A product of T matrices behaves like a power. If the recurrent weights shrink vectors, the product shrinks exponentially
           and the gradient from distant steps vanishes; if they stretch vectors, it can grow exponentially and explode. The code
           isolates the effect of W_h with a matrix whose every direction is scaled by the same factor, a scaled orthogonal matrix,
           and prints the size of the gradient after passing back through 1, 10, 25 and 50 steps.'''),
        CODE('python', '''
def gradient_norms(scale, steps=50, n=32, seed=0):
    q, _ = np.linalg.qr(np.random.default_rng(seed).normal(size=(n, n)))   # a random orthogonal matrix
    W = scale * q                                     # it scales every direction by exactly `scale`
    J, norms = np.eye(n), {}
    for t in range(1, steps + 1):
        J = W.T @ J                                   # pass back through one more step
        if t in (1, 10, 25, 50):
            norms[t] = float(np.linalg.norm(J, 2))
    return norms


for scale in (0.9, 1.0, 1.1):
    print(f"scale {scale}:", {t: f"{v:.3g}" for t, v in gradient_norms(scale).items()})
''', result='''
            scale 0.9: {1: '0.9', 10: '0.349', 25: '0.0718', 50: '0.00515'}
            scale 1.0: {1: '1', 10: '1', 25: '1', 50: '1'}
            scale 1.1: {1: '1.1', 10: '2.59', 25: '10.8', 50: '117'}
            ''', run=True, chain=True),
        P('''A factor of 0.9 per step leaves half a percent of the gradient after 50 steps; a factor of 1.1 multiplies it by more than
           a hundred. Only an exact 1.0 preserves it, and training will not keep the weights there. The tanh derivative, at most
           one, can only shrink things further. Vanishing gradients mean that a plain recurrent network learns short-range patterns
           but cannot learn that something 50 steps back matters; exploding gradients mean occasional enormous updates that wreck
           training. Razvan Pascanu, Tomas Mikolov and Yoshua Bengio analysed both in 2013 and proposed the standard remedy for
           the second.'''),
        H('Gradient clipping'),
        P('''Clipping rescales the whole gradient whenever its norm exceeds a threshold, keeping its direction but capping its
           length, the operation lesson 4 introduced. It does nothing against vanishing gradients but makes exploding ones
           harmless, and it is cheap, so recurrent networks and transformers use it routinely, in PyTorch with
           torch.nn.utils.clip_grad_norm_ between backward() and step().'''),
        CODE('python', '''
def clip_by_norm(grad, max_norm=1.0):
    norm = np.linalg.norm(grad)
    return grad * min(1.0, max_norm / norm), norm


clipped, norm = clip_by_norm(np.array([30.0, -40.0]))
print("norm before:", norm, " clipped gradient:", clipped, " norm after:", np.linalg.norm(clipped))
''', result='''
            norm before: 50.0  clipped gradient: [ 0.6 -0.8]  norm after: 1.0
            ''', run=True, chain=True),
        H('Gates: the LSTM and the GRU'),
        P('''The cure for vanishing gradients came in 1997 from Sepp Hochreiter and Jürgen Schmidhuber: the long short-term memory,
           or LSTM. Its key component is a cell state c_t, a separate memory that is updated by addition rather than by repeated
           multiplication through a squashing function. Three gates, each a sigmoid layer producing values between 0 and 1,
           control the flow: the forget gate decides how much of the old cell state to keep, the input gate how much of a new
           candidate to write, and the output gate how much of the cell to expose as the hidden state. When the forget gate is near
           one and the input gate near zero, the cell carries information unchanged across many steps, and so does its gradient,
           the same idea as the residual connection of lesson 9, discovered two decades earlier.'''),
        F(r'\begin{aligned} \mathbf{f}_t &= \sigma(W_f[\mathbf{h}_{t-1}, \mathbf{x}_t] + \mathbf{b}_f), \quad \mathbf{i}_t = \sigma(W_i[\mathbf{h}_{t-1}, \mathbf{x}_t] + \mathbf{b}_i), \quad \mathbf{o}_t = \sigma(W_o[\mathbf{h}_{t-1}, \mathbf{x}_t] + \mathbf{b}_o) \\ \tilde{\mathbf{c}}_t &= \tanh(W_c[\mathbf{h}_{t-1}, \mathbf{x}_t] + \mathbf{b}_c), \quad \mathbf{c}_t = \mathbf{f}_t \odot \mathbf{c}_{t-1} + \mathbf{i}_t \odot \tilde{\mathbf{c}}_t, \quad \mathbf{h}_t = \mathbf{o}_t \odot \tanh(\mathbf{c}_t) \end{aligned}',
          (r'\mathbf{f}_t, \mathbf{i}_t, \mathbf{o}_t', 'the forget, input and output gates, each between 0 and 1'),
          (r'\mathbf{c}_t', 'the cell state, updated additively'),
          (r'\odot', 'elementwise multiplication'),
          (r'[\mathbf{h}_{t-1}, \mathbf{x}_t]', 'the previous hidden state and current input, concatenated')),
        P('''The gated recurrent unit, or GRU, proposed by Kyunghyun Cho and colleagues in 2014, simplifies the design to two gates
           and no separate cell: an update gate interpolates between the old hidden state and a new candidate, and a reset gate
           controls how much of the old state the candidate sees. It has three sets of weights where the LSTM has four and often
           performs similarly. The code builds the three layers in PyTorch and compares their shapes and sizes.'''),
        CODE('python', '''
import torch
from torch import nn

torch.manual_seed(0)
x = torch.randn(8, 20, 16)                        # 8 sequences, 20 steps, 16 features per step
for layer in (nn.RNN(16, 32, batch_first=True), nn.GRU(16, 32, batch_first=True), nn.LSTM(16, 32, batch_first=True)):
    out, state = layer(x)
    hidden = state[0] if isinstance(state, tuple) else state      # the LSTM returns (h, c)
    print(f"{layer.__class__.__name__:5} output {tuple(out.shape)}  final hidden {tuple(hidden.shape)}  "
          f"parameters {sum(p.numel() for p in layer.parameters())}")
''', result='''
            RNN   output (8, 20, 32)  final hidden (1, 8, 32)  parameters 1600
            GRU   output (8, 20, 32)  final hidden (1, 8, 32)  parameters 4800
            LSTM  output (8, 20, 32)  final hidden (1, 8, 32)  parameters 6400
            ''', run=True, chain=True, env='DL'),
        P('''All three return an output for every step, shape (8, 20, 32) with batch_first=True, and a final hidden state of shape
           (1, 8, 32), the leading 1 counting layers. The plain RNN has 1,600 parameters: 16 x 32 input weights, 32 x 32 recurrent
           weights and two bias vectors of 32, as PyTorch keeps separate biases for input and recurrence. The GRU has three times
           as many and the LSTM four times, one set per gate or candidate.'''),
        H('Stacked, bidirectional and variable-length sequences'),
        P('''Recurrent layers can be stacked, the hidden states of one layer forming the input sequence of the next, with
           num_layers in PyTorch. A bidirectional layer runs one recurrence forwards and another backwards and concatenates their
           states, so each position sees both its past and its future; that suits tagging a complete sentence but not forecasting,
           where the future is unknown. Real batches contain sequences of different lengths, which are padded to a common length;
           the padding must not influence the result, so either the model reads each sequence's state at its true last step, or
           the padded batch is packed with torch.nn.utils.rnn.pack_padded_sequence, which tells the layer to skip the padding.'''),
        H('Measuring memory'),
        P('''A clean test of long memory: each sequence is a string of random symbols from an alphabet of eight, and the label is the
           first symbol. Everything after it is noise, so the network must store the first symbol in its hidden state and carry it
           to the end. With 8 symbols, guessing scores 12.5%. Before training anything, measure the obstacle directly: for sequences of
           length 50, the code computes, at initialisation, the gradient of the loss with respect to the input vector at step 1 and
           at step 50, for each kind of layer. A fourth model is an LSTM whose forget-gate biases are set to 1, a recommendation
           that Rafal Jozefowicz, Wojciech Zaremba and Ilya Sutskever found closes much of the gap between the LSTM and the GRU in
           their large comparison of recurrent architectures. It starts the gate mostly open, so that the cell keeps its contents
           by default.'''),
        CODE('python', MEMORY + '''
x, y = make_sequences(256, 50, seed=1)
loss_fn = nn.CrossEntropyLoss()
for kind, open_gate in [("RNN", False), ("GRU", False), ("LSTM", False), ("LSTM", True)]:
    torch.manual_seed(0)
    model = SequenceClassifier(kind, open_forget_gate=open_gate)
    inputs = model.embed(x)
    inputs.retain_grad()                             # keep the gradient of this intermediate tensor
    states, _ = model.rnn(inputs)
    loss_fn(model.out(states[:, -1]), y).backward()
    reach = inputs.grad.norm(dim=(0, 2))             # gradient size at each step
    name = kind + (", forget gate open" if open_gate else "")
    print(f"{name:24} gradient at step 1: {reach[0].item():.1e}   at step 50: {reach[-1].item():.1e}")
''', result='''
            RNN                      gradient at step 1: 1.7e-18   at step 50: 1.0e-02
            GRU                      gradient at step 1: 7.9e-13   at step 50: 6.2e-03
            LSTM                     gradient at step 1: 3.0e-13   at step 50: 2.9e-03
            LSTM, forget gate open   gradient at step 1: 1.7e-04   at step 50: 2.9e-03
            ''', run=True, chain=True, env='DL'),
        P('''For the plain RNN, the gradient reaching step 1 is about 1e-18, sixteen orders of magnitude below that at step 50:
           vanishing in its purest form. With PyTorch's default initialisation the GRU and the LSTM do better, at 7.9e-13 and
           3.0e-13, but that is still far too little to learn from. The LSTM whose forget gates start open passes 1.7e-4 back to
           step 1, more than half a billion times as much as the default LSTM: when the forget gate is near one, the cell state carries the gradient across
           the sequence. The gated architecture makes long memory possible; the initialisation decides whether training can find
           it. The code then trains the plain RNN on sequences of length 20 and 50, and the LSTM with open forget gates on length
           50, each for 40 epochs with gradient clipping, and evaluates them on 500 new sequences. It takes a minute or two.'''),
        CODE('python', '''
for kind, length, open_gate in [("RNN", 20, False), ("RNN", 50, False), ("LSTM", 50, True)]:
    name = kind + (", forget gate open" if open_gate else "")
    print(f"{name:24} length {length}: validation accuracy {memory_accuracy(kind, length, open_gate):.3f}")
''', result='''
            RNN                      length 20: validation accuracy 1.000
            RNN                      length 50: validation accuracy 0.120
            LSTM, forget gate open   length 50: validation accuracy 0.632
            ''', run=True, chain=True, leaf=True, env='DL'),
        P('''At length 20 the plain RNN learns the task perfectly: with Adam's per-parameter step sizes and clipping, twenty steps are
           within its reach. At length 50 it stays at chance, as its vanishing gradient predicts. The LSTM with open forget gates
           learns, reaching 63% against the 12.5% of guessing. It has not mastered the task in 40 epochs, but it receives a signal
           the RNN never does, and longer training, more data or a wider network would take it further. Lesson 12's attention
           removes the problem altogether, by connecting the last position to the first in a single step.'''),
        H('Using recurrent networks today'),
        P('''Recurrent networks process a sequence one step at a time, so their computation cannot be parallelised across steps, which
           makes training slow on long sequences even on GPUs; and despite gating, information from hundreds of steps back fades.
           For language, transformers have replaced them. They remain useful where data arrives as a stream and must be processed
           step by step with a small, fixed memory, for instance on a sensor or a phone, and in some forecasting models; and
           recent architectures that revisit recurrence for efficiency rely on the same lessons about gradients and gates. For
           tabular time series, such as monthly sales or rainfall, the gradient-boosting and classical forecasting methods of the
           machine learning courses are often more accurate and far easier to maintain, and should be the baseline to beat.'''),
        H('Common mistakes'),
        LIST(
            'Mixing up batch_first: PyTorch\'s recurrent layers expect (T, N, F) unless batch_first=True.',
            'Training recurrent networks without gradient clipping and blaming the occasional loss explosion on bad luck.',
            'Using the output at the last time step for padded sequences, where the last steps are padding.',
            'Forgetting that an LSTM returns a tuple (h, c) as its state, unlike an RNN or a GRU.',
            'Reaching for a recurrent network for a short tabular time series that a simpler model handles better.',
            'Expecting gates alone to deliver long memory; with zero forget-gate biases an LSTM barely beat a plain RNN here.',
        ),
        EX('ex1', 'A recurrence by hand',
           'Follow a one-unit recurrent network as it forgets.',
           '''A recurrent network with one unit computes h_t = tanh(0.5 x_t + 0.8 h_(t-1)), starting from h_0 = 0. Feed it the inputs
              1, 0, 0, 0 and print the hidden state after each step, rounded to 4 decimals, as a list.''',
           solution='''
import math

h, states = 0.0, []
for x in [1, 0, 0, 0]:
    h = math.tanh(0.5 * x + 0.8 * h)
    states.append(round(h, 4))
print(states)
''',
           expected='''
            [0.4621, 0.3537, 0.2757, 0.217]
            ''',
           hint='Update h inside the loop using the previous value of h.',
           hints=['After the first step the input is zero, so each step computes tanh(0.8 * h).'],
           checks=['math.tanh(0.5 * x + 0.8 * h)'],
           starter='''
import math

h = 0.0
''',
           explanation='''The input pushes the state to 0.4621; afterwards each step computes tanh(0.8 h), so the memory of the input
              fades, to 0.3537, 0.2757 and 0.217. A plain recurrent network forgets geometrically, which is the vanishing gradient
              seen in the forward direction.'''),
        EX('ex2', 'Clip a gradient',
           'Implement clipping by norm.',
           '''Clip the gradient [3, 4, 12] to a maximum norm of 5: compute its Euclidean norm, and if it exceeds 5, multiply the
              gradient by 5 divided by the norm. Print the original norm, then the clipped gradient rounded to 4 decimals as a list.''',
           solution='''
import numpy as np

g = np.array([3.0, 4.0, 12.0])
norm = np.linalg.norm(g)
clipped = g * min(1.0, 5 / norm)
print(norm)
print(clipped.round(4).tolist())
''',
           expected='''
            13.0
            [1.1538, 1.5385, 4.6154]
            ''',
           hint='The norm of [3, 4, 12] is 13.',
           hints=['Scale by min(1.0, 5 / norm) so that short gradients are left alone.'],
           checks=['np.linalg.norm(g)', 'min(1.0, 5 / norm)'],
           starter='''
import numpy as np

g = np.array([3.0, 4.0, 12.0])
''',
           explanation='''The norm is 13, above the threshold, so every component is multiplied by 5/13. The clipped gradient points
              in exactly the same direction with length 5.'''),
        SUMMARY(
            'A recurrent layer updates a hidden state from each input with weights shared across time.',
            'Backpropagation through time multiplies one Jacobian per step, so gradients vanish or explode over long spans.',
            'Gradient clipping caps exploding gradients; it does nothing for vanishing ones.',
            'LSTM and GRU gates let information and gradients pass many steps, but initialisation matters: an open forget gate did.',
            'Transformers have replaced recurrent networks for language, but their gradient lessons carry over.',
        ),
    ])

ATTENTION = '''
import numpy as np

rng = np.random.default_rng(0)


def softmax(z, axis=-1):
    z = z - z.max(axis=axis, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=axis, keepdims=True)


def attention(Q, K, V, mask=None):
    """Scaled dot-product attention; mask is True where a query must not look."""
    scores = Q @ K.swapaxes(-1, -2) / np.sqrt(K.shape[-1])
    if mask is not None:
        scores = np.where(mask, -np.inf, scores)
    weights = softmax(scores)
    return weights @ V, weights
'''

L12 = lesson(
    'dl-l12', 'Attention', 'dl-m4',
    objectives=[
        'Explain the bottleneck that attention removes, and the query, key and value view of it',
        'Implement scaled dot-product attention with masking, and justify the scaling by the square root of the dimension',
        'Build multi-head self-attention from projections and check it against PyTorch',
        'Explain why attention needs positional information, and compute sinusoidal positional encodings',
    ],
    prerequisites=['Lessons 2, 10 and 11 of this course', 'Matrix multiplication'],
    references=[
        ('bahdanau-paper', 'Neural machine translation by jointly learning to align and translate'),
        ('attention-paper', 'Section 3.2: scaled dot-product and multi-head attention; 3.5: positional encoding'),
        ('d2l', 'Attention mechanisms and transformers'),
        ('torch-sdpa', 'scaled_dot_product_attention'),
        ('dl-book', 'Section 12.4: natural language processing'),
    ],
    blocks=[
        P('''The first neural translation systems, built from recurrent networks, read the whole source sentence into a single
           hidden vector and then generated the translation from it. Every detail of a long sentence had to squeeze through that
           one vector, and quality fell as sentences grew. In 2014, Dzmitry Bahdanau, Kyunghyun Cho and Yoshua Bengio let the
           decoder look back at all of the encoder's states at every step and decide which ones mattered for the word it was
           producing. That mechanism, attention, turned out to be powerful enough to replace recurrence altogether: the
           transformer of 2017 is built from attention and simple feed-forward layers, and so is every large language model since.
           This lesson builds attention from scratch.'''),
        H('Queries, keys and values'),
        P('''Attention is a soft dictionary lookup. Each item in a collection has a key, describing what it contains, and a value, the
           content itself. A query describes what is being looked for. Attention compares the query with every key, turns the
           comparison scores into weights that are positive and sum to one, with a softmax, and returns the weighted average of the
           values. Unlike a real dictionary, nothing is retrieved exactly: items whose keys match the query best simply contribute
           most. Because every step is differentiable, the network learns what to put in queries, keys and values.'''),
        F(r'\operatorname{Attention}(Q, K, V) = \operatorname{softmax}\left(\frac{Q K^{\top}}{\sqrt{d_k}}\right) V',
          (r'Q', 'the queries, one row per position that is looking'),
          (r'K, V', 'the keys and values, one row per position being looked at'),
          (r'd_k', 'the dimension of the queries and keys')),
        CODE('python', ATTENTION + '''
K = np.array([[1.0, 0.0], [0.0, 1.0], [0.7, 0.7]])       # three items, described by their keys
V = np.array([[10.0, 0.0], [0.0, 10.0], [5.0, 5.0]])     # and their contents
Q = np.array([[4.0, 0.0]])                               # a query that resembles the first key
output, weights = attention(Q, K, V)
print("weights:", weights.round(3), " output:", output.round(2))
''', result='''
            weights: [[0.672 0.04  0.288]]  output: [[8.16 1.84]]
            ''', run=True, chain=True),
        P('''The query resembles the first key, which receives 67% of the weight; the third key, partly similar, gets 29%, and the
           unrelated second key 4%. The output, [8.16, 1.84], is mostly the first value with some of the third mixed in: a soft,
           differentiable version of looking up the first item.'''),
        H('Why divide by the square root of d'),
        P('''The scores are dot products of vectors with d_k components. If the components are independent with mean zero and
           variance one, each product of a query and a key component has variance one, and their sum has variance d_k: the typical
           size of a score grows like the square root of the dimension. Large scores push the softmax into saturation, where one
           weight is nearly one and the rest nearly zero, and its gradients become tiny. Dividing by the square root of d_k keeps
           the scores at unit scale whatever the dimension, the reasoning given in the transformer paper. The code checks both
           claims.'''),
        CODE('python', '''
for d in (4, 64, 512):
    q, k = rng.normal(size=(10000, d)), rng.normal(size=(10000, d))
    dots = (q * k).sum(axis=1)
    print(f"d = {d:3d}: std of q.k {dots.std():6.2f}, after dividing by sqrt(d) {(dots / np.sqrt(d)).std():.2f}")

queries, keys = rng.normal(size=(1000, 512)), rng.normal(size=(1000, 8, 512))   # 1,000 queries, 8 keys each
raw = np.einsum("nd,nkd->nk", queries, keys)
print("average largest of 8 weights, unscaled:", round(float(softmax(raw).max(axis=1).mean()), 3),
      " scaled:", round(float(softmax(raw / np.sqrt(512)).max(axis=1).mean()), 3))
''', result='''
            d =   4: std of q.k   2.00, after dividing by sqrt(d) 1.00
            d =  64: std of q.k   8.08, after dividing by sqrt(d) 1.01
            d = 512: std of q.k  22.58, after dividing by sqrt(d) 1.00
            average largest of 8 weights, unscaled: 0.947  scaled: 0.359
            ''', run=True, chain=True),
        P('''The standard deviation of the raw dot products is 2.00 for d = 4, 8.08 for d = 64 and 22.58 for d = 512, matching the
           square roots of the dimensions, 2, 8 and 22.6; dividing by the square root brings every case back to about 1. The effect
           on attention is large. Over 1,000 random queries, each attending to 8 keys in 512 dimensions, the largest unscaled
           weight averages 0.947, almost a hard choice of a single key, which leaves the others with vanishing gradients. After
           scaling it averages 0.359: still a preference, but a genuine mixture, compared with 0.125 for perfectly uniform
           weights.'''),
        H('Self-attention and the causal mask'),
        P('''In self-attention, the queries, keys and values all come from the same sequence: every position looks at every position,
           including itself, and builds a new representation as a mixture of the others. Each position's vector is projected three
           ways by learned matrices, giving its query, key and value. For a language model that predicts the next word, a position
           must not look at the words after it, which would be cheating. A causal mask sets the scores of future positions to minus
           infinity before the softmax, so their weights become exactly zero.'''),
        CODE('python', '''
T = 4
mask = np.triu(np.ones((T, T), dtype=bool), k=1)         # True above the diagonal: the future
X = rng.normal(size=(T, 8))
_, weights = attention(X, X, X, mask)
print(mask.astype(int))
print(weights.round(2))
''', result='''
            [[0 1 1 1]
             [0 0 1 1]
             [0 0 0 1]
             [0 0 0 0]]
            [[1.   0.   0.   0.  ]
             [0.1  0.9  0.   0.  ]
             [0.01 0.04 0.95 0.  ]
             [0.03 0.15 0.26 0.55]]
            ''', run=True, chain=True),
        P('''The mask has ones above the diagonal. In the weights, the first position can only attend to itself, so its single weight
           is 1; the second spreads its attention over the first two positions; the last over all four. Every row still sums to
           one, and every entry above the diagonal is exactly zero, so no information flows from the future.'''),
        H('Multiple heads'),
        P('''One attention operation produces one weighted average per position, so it can follow one kind of relationship at a time.
           Multi-head attention runs several smaller attention operations in parallel, each with its own projections, so that one
           head can track, for instance, which noun a pronoun refers to while another tracks the previous word. With a model width
           of d and h heads, each head works in d/h dimensions; the heads' outputs are concatenated and mixed by one more
           projection. The cost is the same as one head of full width. The code splits a sequence of 5 vectors of width 8 into 2
           heads of width 4, attends in each, and merges them back.'''),
        CODE('python', '''
d_model, heads = 8, 2
d_head = d_model // heads
W_q, W_k, W_v = (rng.normal(0, d_model ** -0.5, size=(d_model, d_model)) for _ in range(3))
X = rng.normal(size=(5, d_model))                        # 5 positions


def split_heads(M):                                      # (T, d_model) -> (heads, T, d_head)
    return M.reshape(len(M), heads, d_head).transpose(1, 0, 2)


Q, K, V = split_heads(X @ W_q), split_heads(X @ W_k), split_heads(X @ W_v)
causal = np.triu(np.ones((5, 5), dtype=bool), k=1)
out, weights = attention(Q, K, V, causal)
merged = out.transpose(1, 0, 2).reshape(5, d_model)      # concatenate the heads again
print("queries", Q.shape, " weights", weights.shape, " per-head output", out.shape, " merged", merged.shape)
''', result='''
            queries (2, 5, 4)  weights (2, 5, 5)  per-head output (2, 5, 4)  merged (5, 8)
            ''', run=True, chain=True),
        P('''The weights have shape (2, 5, 5): a separate 5 by 5 pattern for each head. The same attention function handled both heads
           at once, because matrix multiplication in NumPy and PyTorch applies to the last two axes and broadcasts over the rest.'''),
        H('Position'),
        P('''Attention has a surprising property: it ignores order. Shuffle the positions of the input and each output is shuffled the
           same way but otherwise unchanged, because a weighted average does not care where its terms came from. For language,
           where "the dog bit the man" and "the man bit the dog" differ, order must be supplied separately. The original transformer
           added to each input vector a positional encoding: sines and cosines of the position at geometrically spaced frequencies,
           so that each position has a unique pattern and nearby positions have similar ones. Many recent models instead learn
           position vectors, or rotate queries and keys by angles that depend on position, the rotary embeddings used in many
           open language models.'''),
        F(r'PE_{(p,\,2i)} = \sin\left(\frac{p}{10000^{2i/d}}\right), \qquad PE_{(p,\,2i+1)} = \cos\left(\frac{p}{10000^{2i/d}}\right)',
          (r'p', 'the position in the sequence'),
          (r'i', 'the index of the sine and cosine pair'),
          (r'd', 'the model width')),
        CODE('python', '''
def positional_encoding(T, d):
    positions = np.arange(T)[:, None]
    i = np.arange(0, d, 2)[None, :]
    angles = positions / 10000 ** (i / d)
    pe = np.zeros((T, d))
    pe[:, 0::2], pe[:, 1::2] = np.sin(angles), np.cos(angles)
    return pe


pe = positional_encoding(50, 32)
print("shape", pe.shape)
print("similarity of position 10 to positions 10, 11, 15 and 30:", [round(float(pe[10] @ pe[j]), 2) for j in (10, 11, 15, 30)])
''', result='''
            shape (50, 32)
            similarity of position 10 to positions 10, 11, 15 and 30: [16.0, 15.31, 11.78, 10.47]
            ''', run=True, chain=True),
        P('''Every encoding has a squared length of 16, because each of its 16 sine and cosine pairs contributes exactly 1, so a
           position's similarity with itself is 16. Neighbouring position 11 scores 15.31, position 15 scores 11.78 and position 30
           only 10.47: similarity falls with distance, which gives attention a way to tell near from far.'''),
        CODE('python', '''
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(8, 3.6))
image = ax.imshow(pe.T, aspect="auto", cmap="RdBu_r", vmin=-1, vmax=1)
ax.set(xlabel="position in the sequence", ylabel="encoding dimension", title="Sinusoidal positional encodings")
ax.grid(False)
fig.colorbar(image, ax=ax, label="value")
''', result='', run=True, chain=True, leaf=True, figure='dl-positional-encoding'),
        FIG('dl-positional-encoding', 'A heatmap with position from 0 to 49 on the horizontal axis and encoding dimension from 0 to 31 on the vertical axis, coloured from blue for minus one to red for plus one. The top rows, the low dimensions, alternate rapidly between red and blue along the positions, like fine vertical stripes. Moving down, the oscillations slow and widen into broad bands. In the bottom half each row is nearly constant across all 50 positions, alternating between dark red rows, the cosines, close to 1, and pale rows, the sines, close to 0.',
            '''Each position gets a unique pattern: low dimensions oscillate quickly, high dimensions slowly, like the hands of a clock running at different speeds.'''),
        H('Cross-attention'),
        P('''In self-attention, queries, keys and values all come from one sequence. In cross-attention, the queries come from one
           sequence and the keys and values from another. A translation model's decoder uses cross-attention to consult the encoded
           source sentence while generating each target word, which is exactly Bahdanau's mechanism; an image-captioning model's
           text decoder attends over features of image regions; and a retrieval-augmented model can attend over passages fetched
           from a document store. The attention function is the same in every case: only the origin of the three inputs changes.'''),
        H('Do attention weights explain a prediction?'),
        P('''Attention weights are easy to plot, and it is tempting to read them as an explanation of what the model looked at. They
           are a weak guide. A large network has many heads in many layers, each mixing representations that already mix
           information from every position, so a weight in a late layer says little about which input words drove the output.
           Different weight patterns can also lead to the same prediction. Attention maps are useful for spotting gross problems,
           such as a model attending only to padding, but claims about why a model decided something need the more careful
           attribution and testing methods of the explainability lessons in the machine learning courses.'''),
        H('Checking against PyTorch'),
        P('''PyTorch provides attention as torch.nn.functional.scaled_dot_product_attention, which chooses fast implementations on
           each kind of hardware and accepts is_causal=True for the causal mask. Applied to the same queries, keys and values as the
           multi-head example above, it should agree with the NumPy version.'''),
        CODE('python', '''
import torch
import torch.nn.functional as F

theirs = F.scaled_dot_product_attention(*(torch.tensor(a) for a in (Q, K, V)), is_causal=True)
print("PyTorch agrees with the NumPy version:", np.allclose(out, theirs.numpy()))
''', result='''
            PyTorch agrees with the NumPy version: True
            ''', run=True, chain=True, env='DL'),
        H('Why attention scaled so well'),
        P('''Attention was not the first mechanism to connect distant positions, but it was the first that suited the hardware. A
           recurrent network must finish step t before starting step t + 1. Attention computes all positions with a few large
           matrix multiplications, the operation GPUs perform best, so a transformer of the same size trains many times faster on
           long sequences. That speed made it practical to train much larger models on much more data, and lesson 15 shows how
           consistently language models improve as both grow. A good part of attention's success is therefore an engineering
           success: it made scale affordable.'''),
        H('Making attention cheaper'),
        P('''The T by T score matrix is the bottleneck for long contexts, both in computation and in the memory needed to store it.
           Several lines of work address this. Exact attention can be computed in tiles that never materialise the whole matrix,
           which saves memory without changing the result; PyTorch's scaled_dot_product_attention dispatches to such kernels where
           the hardware supports them. Other methods restrict each position to a local window or a sparse pattern of positions,
           trading some expressiveness for linear cost. And at generation time, the keys and values of earlier positions are cached
           rather than recomputed for each new token, the key-value cache whose memory cost lesson 15 works out.'''),
        H('The cost of attention'),
        TABLE(['Property', 'Recurrent network', 'Self-attention'], [
            ['steps between two positions', 'up to the sequence length', 'one'],
            ['computation across positions', 'sequential', 'parallel'],
            ['cost for a sequence of length T', 'grows like T', 'grows like T squared'],
            ['memory of order', 'built into the hidden state', 'supplied by positional encodings'],
        ]),
        P('''Every position can reach every other in a single step, and all positions are computed at once, which suits GPUs. The price
           is the T by T matrix of scores: doubling the context length quadruples the cost of attention, which is why the context
           windows of language models are limited and why so much research goes into cheaper variants. Module 5 assembles attention,
           feed-forward layers, residual connections and layer normalisation into the transformer.'''),
        H('Common mistakes'),
        LIST(
            'Forgetting the division by the square root of d_k, so the softmax saturates as the model grows.',
            'Building the causal mask the wrong way round, letting positions see the future and making training look far too easy.',
            'Masking with a large negative number in half precision, where it overflows; use the library\'s masking support.',
            'Splitting heads with a reshape that mixes up positions and features; check shapes at every step.',
            'Forgetting positional information, so the model treats its input as an unordered set.',
        ),
        EX('ex1', 'Attention weights by hand',
           'Compute attention weights for one query.',
           '''A query q = [1, 2] attends over three keys [1, 0], [0, 1] and [1, 1], with d_k = 2. Compute the scores q . k divided by
              sqrt(2), turn them into weights with a softmax, and print the weights rounded to 3 decimals as a list.''',
           solution='''
import numpy as np

q = np.array([1.0, 2.0])
keys = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
scores = keys @ q / np.sqrt(2)
weights = np.exp(scores) / np.exp(scores).sum()
print(weights.round(3).tolist())
''',
           expected='''
            [0.14, 0.284, 0.576]
            ''',
           hint='The raw dot products are 1, 2 and 3.',
           hints=['Divide by np.sqrt(2) before the softmax.'],
           checks=['keys @ q / np.sqrt(2)', 'np.exp(scores)'],
           starter='''
import numpy as np

q = np.array([1.0, 2.0])
keys = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
''',
           explanation='''The third key matches the query best, with a dot product of 3, and receives the largest weight; the scaling
              by sqrt(2) softens the contrast between the three.'''),
        EX('ex2', 'Build a causal mask',
           'Construct the mask that hides the future.',
           '''For a sequence of length 5, build a boolean mask that is True exactly where a query position i would look at a later key
              position j > i. Print the number of True entries, then the mask's first row as a list of integers.''',
           solution='''
import numpy as np

mask = np.triu(np.ones((5, 5), dtype=bool), k=1)
print(int(mask.sum()))
print(mask[0].astype(int).tolist())
''',
           expected='''
            10
            [0, 1, 1, 1, 1]
            ''',
           hint='np.triu with k=1 keeps the entries strictly above the diagonal.',
           hints=['A 5 by 5 matrix has 10 entries above its diagonal.'],
           checks=['np.triu(', 'k=1'],
           starter='''
import numpy as np
''',
           explanation='''Position 0 may look only at itself, so the four later positions in its row are masked; position 4 may look
              at everything. In total 4 + 3 + 2 + 1 = 10 of the 25 pairs are hidden.'''),
        SUMMARY(
            'Attention compares a query with every key and returns the softmax-weighted average of the values.',
            'Scores are divided by sqrt(d_k) so that their scale, and the softmax, stay stable as dimensions grow.',
            'Self-attention draws queries, keys and values from one sequence; a causal mask hides the future.',
            'Multi-head attention runs several attentions in smaller subspaces and concatenates them.',
            'Attention ignores order, so positions are added explicitly, for example with sinusoidal encodings.',
        ),
    ])

LESSONS = [L10, L11, L12]

QUIZ = quiz('dl-m4-quiz', 'Module 4 quiz: sequences, embeddings and attention', 'dl-m4', difficulty='Advanced', minutes=12, questions=[
    Q('mcq', 'Why does a plain recurrent network struggle to learn dependencies across 50 steps?',
      ['It has too many parameters', 'The gradient is multiplied by a Jacobian per step and shrinks or grows exponentially', 'It cannot process sequences longer than 10', 'Its hidden state is reset every step'], 1,
      '''Backpropagation through time multiplies one factor per step.''',
      ('pascanu-2013', 'Exploding and vanishing gradients')),
    Q('scenario', 'A recurrent model\'s loss occasionally jumps to a huge value and training never recovers. What is the standard remedy?',
      ['Remove the output layer', 'Clip the gradient norm before each optimiser step', 'Use a larger learning rate', 'Shuffle the time steps'], 1,
      '''Clipping caps exploding gradients.''',
      ('torch-clip-grad', 'clip_grad_norm_')),
    Q('mcq', 'What lets an LSTM carry information across many steps?',
      ['A larger hidden size', 'A cell state updated additively under the control of forget and input gates', 'Convolution over time', 'Skipping every second input'], 1,
      '''With the forget gate near 1, the cell state passes through almost unchanged.''',
      ('olah-lstm', 'The core idea')),
    Q('code-output', 'How many parameters does nn.RNN(16, 32) have?',
      ['1,568', '1,600', '4,800', '6,400'], 1,
      '''16 x 32 + 32 x 32 + 32 + 32: PyTorch keeps two bias vectors.''',
      ('torch-lstm', 'Variables: weights and biases'),
      code='''
        layer = nn.RNN(16, 32)
        print(sum(p.numel() for p in layer.parameters()))
        ''', lang='python'),
    Q('mcq', 'Why can a dense embedding express similarity when a one-hot vector cannot?',
      ['It is longer', 'Its learned values can place related words close together, while one-hot vectors are all mutually orthogonal', 'It uses integers', 'It is sorted alphabetically'], 1,
      '''Every pair of one-hot vectors has dot product zero.''',
      ('word2vec-paper', 'Introduction')),
    Q('true-false', 'True or false: nn.Embedding computes the same result as multiplying a one-hot vector by its weight matrix, but by looking up a row.',
      ['True', 'False'], 0,
      '''Selecting a row is equivalent and far cheaper.''',
      ('torch-embedding', 'Embedding')),
    Q('scenario', 'Word embeddings trained on a news archive associate some occupations with one gender. What is the most appropriate response?',
      ['Nothing, the vectors are objective', 'Measure the associations, document the data, and test downstream systems for unequal outcomes', 'Use a smaller embedding size', 'Retrain with a different random seed'], 1,
      '''Embeddings reproduce associations in their training text.''',
      ('bolukbasi-2016', 'Abstract')),
    Q('mcq', 'Why are attention scores divided by the square root of d_k?',
      ['To make them positive', 'Dot products of d_k-dimensional vectors have variance growing with d_k, which would saturate the softmax', 'To save memory', 'To make attention causal'], 1,
      '''Scaling keeps scores at unit variance.''',
      ('attention-paper', 'Section 3.2.1')),
    Q('code-output', 'What does this print?',
      ['6', '10', '15', '16'], 0,
      '''A 4 by 4 matrix has 6 entries strictly above the diagonal.''',
      ('d2l', 'Masked attention'),
      code='''
        mask = np.triu(np.ones((4, 4), dtype=bool), k=1)
        print(int(mask.sum()))
        ''', lang='python'),
    Q('mcq', 'In self-attention, what happens if the input positions are shuffled and no positional information is used?',
      ['The outputs are unchanged and in the original order', 'The outputs are shuffled the same way but otherwise unchanged', 'The model raises an error', 'The attention weights all become equal'], 1,
      '''Attention is permutation-equivariant, so order must be supplied separately.''',
      ('attention-paper', 'Section 3.5: positional encoding')),
    Q('multiple-answer', '''Which are true of multi-head attention? (1) Each head has its own query, key and value projections (2) Heads
       work in smaller subspaces of the model width (3) Head outputs are concatenated and projected (4) It requires a recurrent layer''',
      ['1, 2 and 3', '4 only', '1 and 4', 'All four'], 0,
      '''No recurrence is involved.''',
      ('attention-paper', 'Section 3.2.2: multi-head attention')),
    Q('scenario', 'Doubling the context length of a transformer roughly does what to the cost of its attention layers?',
      ['Halves it', 'Doubles it', 'Quadruples it', 'Leaves it unchanged'], 2,
      '''The score matrix is T by T.''',
      ('d2l', 'Self-attention: comparing CNNs, RNNs and self-attention')),
])
