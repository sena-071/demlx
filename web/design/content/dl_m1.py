"""Deep Learning, module 1: neural networks from first principles, in NumPy."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, F, FIG, EX, Q, lesson, quiz

M = ('dl-m1', 'Neural Networks from First Principles')

PERCEPTRON = '''
import numpy as np


def train_perceptron(X, y, epochs=10, lr=1.0):
    """Rosenblatt's rule: after each mistake, move the weights towards (or away from) the input."""
    w, b, errors_per_epoch = np.zeros(X.shape[1]), 0.0, []
    for _ in range(epochs):
        errors = 0
        for xi, yi in zip(X, y):
            prediction = 1 if xi @ w + b > 0 else 0
            if prediction != yi:
                w += lr * (yi - prediction) * xi
                b += lr * (yi - prediction)
                errors += 1
        errors_per_epoch.append(errors)
    return w, b, errors_per_epoch
'''

L1 = lesson(
    'dl-l1', 'The Artificial Neuron and the Perceptron', 'dl-m1',
    objectives=[
        'Write a neuron as a weighted sum plus a bias passed through an activation, and compute it in NumPy',
        'Train a perceptron with its learning rule and state when it is guaranteed to converge',
        'Explain geometrically why a single neuron cannot represent XOR',
        'Compare step, sigmoid, tanh and ReLU activations and their derivatives, and say why smooth ones are needed',
    ],
    prerequisites=['Mathematics for Machine Learning: vectors, dot products and derivatives',
                   'Classification in Depth: logistic regression'],
    references=[
        ('nielsen-nndl', 'Chapter 1: perceptrons and sigmoid neurons'),
        ('dl-book', 'Chapter 6: deep feedforward networks'),
        ('d2l', 'Multilayer perceptrons: activation functions'),
    ],
    blocks=[
        P('''Deep learning builds models from one simple unit, repeated thousands or billions of times. A modern language model and
           a network that reads handwritten digits are made of the same parts: weighted sums, nonlinear functions, and a rule
           for adjusting the weights. This module builds those parts from scratch in NumPy, with no deep learning library, so
           that every later idea, from vanishing gradients to attention, rests on something you have computed yourself. Libraries
           such as PyTorch arrive in module 2; by then you will know what they automate. Every formula in these lessons is paired
           with code that computes it, so that each symbol has a number you can check next to it.'''),
        H('The neuron'),
        P('''An artificial neuron takes a vector of inputs, multiplies each by a weight, adds them up with a bias, and passes the
           total through an activation function. The weights say how much each input matters and in which direction; the bias
           shifts the point at which the neuron responds.'''),
        F(r'a = \varphi(z), \qquad z = \mathbf{w} \cdot \mathbf{x} + b = \sum_{i=1}^{d} w_i x_i + b',
          (r'\mathbf{x}', 'the input vector, with d features'),
          (r'\mathbf{w}', 'the weight vector, one weight per feature'),
          (r'b', 'the bias, a single number'),
          (r'z', 'the pre-activation: a weighted sum, a single number'),
          (r'\varphi', 'the activation function'),
          (r'a', 'the activation: the neuron\'s output')),
        P('''Geometrically, the equation z = 0 describes a line in two dimensions, a plane in three, and a hyperplane in general.
           The weight vector is perpendicular to it, and the sign of z says on which side an input falls. The neuron below
           scores the risk of a poor harvest from two inputs, the season's rainfall in hundreds of millimetres and the fertiliser
           applied in hundreds of kilograms per hectare. The weights are set by hand for illustration; learning them is the
           subject of the rest of this module.'''),
        CODE('python', '''
import numpy as np

w = np.array([-1.2, -0.8])        # more rain and more fertiliser both lower the risk
b = 3.0
for rainfall, fertiliser in [(1.0, 0.5), (2.5, 1.0), (3.5, 2.0)]:
    x = np.array([rainfall, fertiliser])
    z = w @ x + b
    a = 1 / (1 + np.exp(-z))      # sigmoid activation: a score between 0 and 1
    print(f"rain {rainfall}, fertiliser {fertiliser}: z = {z:5.2f}, risk score = {a:.3f}")
''', result='''
            rain 1.0, fertiliser 0.5: z =  1.40, risk score = 0.802
            rain 2.5, fertiliser 1.0: z = -0.80, risk score = 0.310
            rain 3.5, fertiliser 2.0: z = -2.80, risk score = 0.057
            ''', run=True),
        P('''The weighted sum z grows more negative as rainfall and fertiliser increase, and the sigmoid squashes it into a score
           between 0 and 1. The numbers are invented; the point is the mechanics, which are the same in every neuron of every
           network: a dot product, a bias, a nonlinearity.'''),
        H('An analogy, not a model of the brain'),
        P('''The vocabulary of neurons, weights and activations comes from biology. A biological neuron receives signals through
           synapses of different strengths and fires when its total input passes a threshold, and the artificial neuron was
           inspired by that picture. The resemblance ends there. Real neurons communicate in timed spikes, change their
           connections by mechanisms that are still being studied, and are organised very differently from the layers of this
           course. Treat the artificial neuron as what it is, a small differentiable function, and judge networks by what they
           compute, not by how brain-like their names sound.'''),
        H('The perceptron'),
        P('''Frank Rosenblatt's perceptron, published in 1958, was the first neuron that learned its weights from examples. It uses
           the step activation, outputting 1 when z is positive and 0 otherwise, and a simple rule: present the examples one at
           a time, and after each mistake, nudge the weights.'''),
        F(r'\mathbf{w} \leftarrow \mathbf{w} + \eta\,(y - \hat{y})\,\mathbf{x}, \qquad b \leftarrow b + \eta\,(y - \hat{y})',
          (r'y', 'the true label, 0 or 1'),
          (r'\hat{y}', 'the perceptron\'s prediction, 0 or 1'),
          (r'\eta', 'the learning rate, a positive number'),
          (r'\mathbf{x}', 'the input that was misclassified')),
        P('''When the prediction is right, y minus the prediction is zero and nothing changes. When the perceptron says 0 but the
           answer is 1, the weights move towards the input, so its dot product with that input grows; when it says 1 but the
           answer is 0, they move away. The function below implements the rule and records the number of mistakes in each pass
           over the data, an epoch. It learns the logical AND of two inputs.'''),
        CODE('python', PERCEPTRON + '''
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
w, b, errors = train_perceptron(X, np.array([0, 0, 0, 1]))
print("weights", w, "bias", b)
print("errors per epoch", errors)
print("predictions", [(1 if x @ w + b > 0 else 0) for x in X])
''', result='''
            weights [2. 1.] bias -2.0
            errors per epoch [1, 3, 3, 2, 1, 0, 0, 0, 0, 0]
            predictions [0, 0, 0, 1]
            ''', run=True, chain=True),
        P('''After five epochs the perceptron makes no more mistakes, and the line 2x1 + x2 - 2 = 0 separates the one positive
           example from the three negatives. Many other lines would do; the perceptron stops at the first it finds. It has no
           notion of a best line: one that passes close to the training points will misclassify new points that fall slightly
           to the wrong side. Support vector machines, from the classification course, answer that by choosing the separating
           line with the widest margin, and networks trained on a smooth loss, as from lesson 3, keep improving their confidence
           even after every training example is correct.'''),
        P('''This is not luck. The perceptron convergence theorem states that if some line, or hyperplane, separates the two classes
           with a margin, the rule makes a bounded number of mistakes and then stops changing. If every input lies within
           distance R of the origin and the best separating hyperplane leaves a gap of at least gamma on each side, the number of
           mistakes is at most:'''),
        F(r'\text{mistakes} \le \left(\frac{R}{\gamma}\right)^2',
          (r'R', 'the largest length of any input vector'),
          (r'\gamma', 'the margin: the distance from the separating hyperplane to the closest example')),
        P('''Well-separated classes, with a large margin, are learned quickly; classes that almost touch take many corrections.
           The guarantee holds only when a separating hyperplane exists. The next example is learned from 200 points in two
           seeded clusters, which a line can separate.'''),
        CODE('python', '''
import matplotlib.pyplot as plt

rng = np.random.default_rng(1)
n = 100
points = np.vstack([rng.normal([2.0, 2.0], 0.6, (n, 2)), rng.normal([-1.0, -0.5], 0.6, (n, 2))])
labels = np.array([1] * n + [0] * n)
order = rng.permutation(2 * n)
points, labels = points[order], labels[order]

w, b, errors = train_perceptron(points, labels, epochs=10, lr=0.1)
print("errors per epoch", errors)
print("training accuracy", ((points @ w + b > 0).astype(int) == labels).mean())

fig, ax = plt.subplots(figsize=(6, 4.5))
ax.scatter(*points[labels == 1].T, s=18, color="#0072B2", label="class 1")
ax.scatter(*points[labels == 0].T, s=18, color="#D55E00", marker="s", label="class 0")
xs = np.linspace(-3, 4, 2)
ax.plot(xs, -(w[0] * xs + b) / w[1], color="#1F2937", linewidth=1.5, label="learned boundary")
ax.set(xlim=(-3, 4), ylim=(-3, 4), xlabel="feature 1", ylabel="feature 2", title="A perceptron separates two clusters")
ax.legend(loc="upper left")
''', result='''
            errors per epoch [2, 1, 0, 0, 0, 0, 0, 0, 0, 0]
            training accuracy 1.0
            ''', run=True, chain=True, figure='dl-perceptron-boundary'),
        FIG('dl-perceptron-boundary', 'A scatter plot of two clusters: blue circles centred near (2, 2) in the upper right and vermilion squares centred near (-1, -0.5) in the lower left. A dark straight line runs between them, from the upper left to the lower right, with every blue point on one side and every vermilion point on the other.',
            '''After three mistakes in total, the perceptron's line separates the two clusters perfectly. It is one of many lines that would.'''),
        H('The limit of one neuron: XOR'),
        P('''The exclusive OR of two inputs is 1 when exactly one of them is 1. Plot its four cases and the problem is visible: the
           two positive points, (0, 1) and (1, 0), sit on one diagonal and the two negatives on the other. No single line puts
           both positives on one side and both negatives on the other. A perceptron trained on XOR never settles.'''),
        CODE('python', '''
w, b, errors = train_perceptron(X, np.array([0, 1, 1, 0]))
print("errors per epoch", errors)
''', result='''
            errors per epoch [2, 3, 4, 4, 4, 4, 4, 4, 4, 4]
            ''', run=True, chain=True),
        P('''Every epoch ends with all four examples misclassified in turn, as each correction undoes the previous one. Marvin Minsky
           and Seymour Papert's 1969 analysis of such limits contributed to a long decline in neural network research. The
           solution, a hidden layer of neurons that first transforms the inputs into a space where a line does work, was known in
           principle, but nobody had an efficient way to train it. That way, backpropagation, is lesson 3; the hidden layer that
           solves XOR is lesson 2.'''),
        H('From steps to smooth activations'),
        P('''The perceptron's rule works because each neuron's error can be read directly from its output. Inside a network, a
           hidden neuron has no label of its own, and the only way to know how to change its weights is to ask how the loss would
           change if they moved slightly: a derivative. The step function's derivative is zero everywhere except at zero, where
           it is undefined, so it says nothing. Networks therefore use activations with useful derivatives.'''),
        TABLE(['Activation', 'Formula', 'Derivative', 'Output range', 'Notes'], [
            ['step', '1 if z > 0, else 0', '0 (undefined at 0)', '0 or 1', 'the original perceptron; cannot be trained by gradients'],
            ['sigmoid', '1 / (1 + e^(-z))', 'sigma(z) (1 - sigma(z))', '0 to 1', 'smooth; saturates; derivative at most 0.25'],
            ['tanh', '(e^z - e^(-z)) / (e^z + e^(-z))', '1 - tanh(z)^2', '-1 to 1', 'zero-centred; still saturates'],
            ['ReLU', 'max(0, z)', '1 if z > 0, else 0', '0 to infinity', 'cheap; no saturation for z > 0; units can die'],
            ['leaky ReLU', 'z if z > 0, else 0.01 z', '1 or 0.01', 'all reals', 'keeps a small gradient for z < 0'],
        ]),
        F(r'\sigma(z) = \frac{1}{1 + e^{-z}}, \qquad \sigma\'(z) = \sigma(z)\,\bigl(1 - \sigma(z)\bigr)',
          (r'\sigma(z)', 'the sigmoid of z'),
          (r'\sigma\'(z)', 'its derivative, written with the function\'s own value')),
        P('''The sigmoid's derivative can be computed from its output alone, which made it convenient in early networks. Its
           weakness is visible in the numbers below: the derivative never exceeds 0.25, and far from zero it almost vanishes. A
           unit whose input is large in either direction is saturated, and a gradient passing back through it is multiplied by
           almost nothing.'''),
        CODE('python', '''
z = np.linspace(-4, 4, 9)
sigmoid = 1 / (1 + np.exp(-z))
print("z              ", z)
print("sigmoid        ", np.round(sigmoid, 3))
print("sigmoid slope  ", np.round(sigmoid * (1 - sigmoid), 3))
print("tanh slope     ", np.round(1 - np.tanh(z) ** 2, 3))
print("ReLU slope     ", (z > 0).astype(float))
''', result='''
            z               [-4. -3. -2. -1.  0.  1.  2.  3.  4.]
            sigmoid         [0.018 0.047 0.119 0.269 0.5   0.731 0.881 0.953 0.982]
            sigmoid slope   [0.018 0.045 0.105 0.197 0.25  0.197 0.105 0.045 0.018]
            tanh slope      [0.001 0.01  0.071 0.42  1.    0.42  0.071 0.01  0.001]
            ReLU slope      [0. 0. 0. 0. 0. 1. 1. 1. 1.]
            ''', run=True, chain=True),
        P('''Tanh's slope reaches 1 at zero but falls even faster than the sigmoid's away from it. ReLU's slope is exactly 1 for any
           positive input, however large, and exactly 0 for negative ones; at zero, where the derivative is undefined, the
           convention is 0, as printed. In a network
           of many layers, gradients are products of such slopes, one per layer: a product of numbers no larger than 0.25 shrinks
           geometrically, which is the vanishing gradient problem of module 2, while a product of ones does not. That is the main
           reason ReLU and its relatives replaced the sigmoid in hidden layers. Their own weakness is the dying unit: a ReLU whose
           input is negative for every example has zero gradient and stops learning for good.'''),
        CODE('python', '''
z = np.linspace(-4, 4, 401)
s = 1 / (1 + np.exp(-z))
fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.6))
for name, values, slope, color in [("sigmoid", s, s * (1 - s), "#0072B2"),
                                   ("tanh", np.tanh(z), 1 - np.tanh(z) ** 2, "#D55E00"),
                                   ("ReLU", np.maximum(z, 0), (z > 0).astype(float), "#009E73")]:
    left.plot(z, values, color=color, label=name)
    right.plot(z, slope, color=color, label=name)
left.set(title="Activations", xlabel="z", ylim=(-1.2, 2.2))
right.set(title="Their derivatives", xlabel="z", ylim=(-0.1, 1.1))
left.legend(loc="upper left")
fig.tight_layout()
''', result='', run=True, chain=True, figure='dl-activations'),
        FIG('dl-activations', 'Two line charts side by side. Left, activations: the blue sigmoid is an S-curve from 0 to 1; the vermilion tanh is a steeper S-curve from -1 to 1; the green ReLU is flat at 0 for negative z and a straight rising line for positive z. Right, derivatives: the sigmoid\'s is a low bump peaking at 0.25 at zero, tanh\'s a taller bump peaking at 1, and ReLU\'s a step from 0 to 1 at zero.',
            '''The sigmoid's slope never exceeds 0.25 and fades away from zero; ReLU's slope is 1 for every positive input.'''),
        H('Scale your inputs'),
        P('''The weighted sum treats every feature alike, so features on very different scales distort learning. If one input is
           measured in millimetres of rain, in the hundreds, and another in tonnes, below ten, the first dominates z, and every
           update the perceptron makes, being proportional to the input, moves the first weight far more than the second. Gradient
           methods suffer the same way: the loss surface becomes a long narrow valley in which steps zigzag. Standardising each
           feature to mean zero and standard deviation one, with statistics computed on the training data only, as the earlier
           machine learning courses did, is the first preprocessing step for almost every neural network.'''),
        H('A neuron you already know'),
        P('''A single sigmoid neuron trained with the cross-entropy loss is exactly logistic regression, from the classification
           course: a weighted sum, a sigmoid, and a loss that rewards confident correct probabilities. A single neuron with no
           activation, trained on squared error, is linear regression. Deep learning does not replace those models; it stacks
           them. The last layer of almost every classifier in this course is a set of such neurons, one per class, reading
           features that earlier layers learned instead of features a person designed.'''),
        TIP('''When a network misbehaves, inspect its neurons as you would a linear model: the distribution of their pre-activations,
           how many ReLUs are inactive for every input, whether sigmoid outputs are stuck near 0 or 1. Most training failures
           show up there first.'''),
        H('Common mistakes'),
        LIST(
            'Forgetting the bias, which forces every decision boundary through the origin.',
            'Expecting a single neuron, or a network without nonlinear activations, to learn XOR-like patterns.',
            'Using the step function where gradients are needed.',
            'Using sigmoid activations in deep hidden layers, where their small slopes multiply into vanishing gradients.',
            'Reading the perceptron convergence theorem as a guarantee for data that is not linearly separable.',
        ),
        EX('ex1', 'Train a perceptron on OR',
           'Complete the perceptron update and learn the OR function.',
           '''The starter defines the four inputs and the labels of OR, and a training loop missing its update. Inside the
              if-statement, update w and b with Rosenblatt's rule using lr = 1.0 and count the mistake. Print the final weights,
              the bias and the list of errors per epoch, in that order, on separate lines.''',
           solution='''
import numpy as np

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
y = np.array([0, 1, 1, 1])
w, b, lr, history = np.zeros(2), 0.0, 1.0, []
for epoch in range(6):
    errors = 0
    for xi, yi in zip(X, y):
        prediction = 1 if xi @ w + b > 0 else 0
        if prediction != yi:
            w += lr * (yi - prediction) * xi
            b += lr * (yi - prediction)
            errors += 1
    history.append(errors)
print(w)
print(b)
print(history)
''',
           expected='''
            [1. 1.]
            0.0
            [1, 2, 1, 0, 0, 0]
            ''',
           hint='The update adds lr * (yi - prediction) times the input to w, and the same factor to b.',
           hints=['Write w += lr * (yi - prediction) * xi.', 'Do not forget errors += 1 inside the if-statement.'],
           checks=['w += lr * (yi - prediction) * xi', 'b += lr * (yi - prediction)'],
           starter='''
import numpy as np

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
y = np.array([0, 1, 1, 1])
w, b, lr, history = np.zeros(2), 0.0, 1.0, []
for epoch in range(6):
    errors = 0
    for xi, yi in zip(X, y):
        prediction = 1 if xi @ w + b > 0 else 0
        if prediction != yi:
            pass  # update w, b and errors here
    history.append(errors)
''',
           explanation='''OR is linearly separable, so the mistakes reach zero within a few epochs and the weights stop changing,
              as the convergence theorem promises.'''),
        EX('ex2', 'Check a derivative numerically',
           'Confirm the sigmoid derivative identity with finite differences.',
           '''For z = -2, 0 and 2, compute the sigmoid's derivative two ways: with the identity sigma(z)(1 - sigma(z)), and with
              the central difference (sigma(z + h) - sigma(z - h)) / (2h) for h = 1e-5. Print the identity's values rounded to 4
              decimals, then whether the largest absolute difference between the two is below 1e-9.''',
           solution='''
import numpy as np


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


z = np.array([-2.0, 0.0, 2.0])
h = 1e-5
identity = sigmoid(z) * (1 - sigmoid(z))
numeric = (sigmoid(z + h) - sigmoid(z - h)) / (2 * h)
print(np.round(identity, 4))
print(np.abs(identity - numeric).max() < 1e-9)
''',
           expected='''
            [0.105 0.25  0.105]
            True
            ''',
           hint='A central difference evaluates the function a small step either side of z.',
           hints=['numeric = (sigmoid(z + h) - sigmoid(z - h)) / (2 * h)',
                  'Compare with np.abs(identity - numeric).max().'],
           checks=['(sigmoid(z + h) - sigmoid(z - h)) / (2 * h)', 'sigmoid(z) * (1 - sigmoid(z))'],
           starter='''
import numpy as np


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


z = np.array([-2.0, 0.0, 2.0])
h = 1e-5
''',
           explanation='''The two agree to about ten decimal places. Checking analytic derivatives against finite differences is
              the habit lesson 3 relies on to verify backpropagation.'''),
        SUMMARY(
            'A neuron computes an activation of a weighted sum plus a bias; z = 0 is a hyperplane.',
            'The perceptron rule moves weights towards misclassified inputs and converges when the classes are linearly separable.',
            'One neuron cannot represent XOR; hidden layers can.',
            'Training by gradients needs activations with useful derivatives: sigmoid and tanh saturate, ReLU does not for z > 0.',
            'A sigmoid neuron with cross-entropy is logistic regression; deep networks stack such units.',
        ),
    ])

L2 = lesson(
    'dl-l2', 'Layers, Forward Propagation and Loss', 'dl-m1',
    objectives=[
        'Compute a forward pass through a multi-layer network with matrix products, tracking the shape of every array',
        'Solve XOR with one hidden layer and explain what the hidden units compute',
        'Pair output activations with losses: squared error, binary cross-entropy, and softmax with cross-entropy',
        'State the universal approximation theorem and explain what it does not promise',
    ],
    prerequisites=['Lesson 1 of this course', 'Mathematics for Machine Learning: matrices and probability'],
    references=[
        ('dl-book', 'Chapter 6: output units and cost functions'),
        ('nielsen-nndl', 'Chapter 4: a visual proof that neural nets can compute any function'),
        ('d2l', 'Softmax regression and the cross-entropy loss'),
        ('numpy-broadcasting', 'Broadcasting rules'),
    ],
    blocks=[
        P('''A single neuron draws one line. A layer of neurons draws many lines at once, and a second layer combines them, which is
           how networks represent patterns that no single line can. This lesson builds that forward pass from matrix products,
           solves the XOR problem that stopped the perceptron, and then turns to the question every network must answer before it
           can learn: how wrong is it? The answer is the loss function, and choosing it well matters as much as choosing the
           architecture.'''),
        H('A layer is a matrix product'),
        P('''Stack the weight vectors of h neurons as the columns of a matrix W, with d rows, one per input feature, and their
           biases in a vector b. A whole layer is then one matrix product, a broadcast addition and an elementwise activation.
           Networks process examples in batches, so the input is itself a matrix with one row per example.'''),
        F(r'H = \varphi(XW + \mathbf{b}), \qquad X \in \mathbb{R}^{n \times d},\; W \in \mathbb{R}^{d \times h},\; \mathbf{b} \in \mathbb{R}^{h},\; H \in \mathbb{R}^{n \times h}',
          (r'n', 'the number of examples in the batch'),
          (r'd', 'the number of input features'),
          (r'h', 'the number of neurons in the layer'),
          (r'XW + \mathbf{b}', 'the pre-activations; b is added to every row by broadcasting'),
          (r'H', 'the layer\'s output, which becomes the next layer\'s input')),
        P('''The shapes tell the whole story: the number of columns of one layer's output must equal the number of rows of the next
           layer's weights, and the batch size n passes through untouched. A layer with d inputs and h outputs has d times h
           weights and h biases. The code builds a network with 4 inputs, two hidden layers of 8 ReLU units and 3 outputs, and
           follows a batch of 32 examples through it.'''),
        CODE('python', '''
import numpy as np

rng = np.random.default_rng(0)
X = rng.normal(size=(32, 4))                  # a batch of 32 examples with 4 features
sizes = [4, 8, 8, 3]
A, parameters = X, 0
for d_in, d_out in zip(sizes[:-1], sizes[1:]):
    W = rng.normal(0, np.sqrt(2 / d_in), (d_in, d_out))
    b = np.zeros(d_out)
    Z = A @ W + b
    A = np.maximum(Z, 0) if d_out != sizes[-1] else Z      # ReLU in hidden layers, raw scores at the output
    parameters += W.size + b.size
    print(f"W {W.shape}  ->  output {A.shape}")
print("parameters:", parameters)
''', result='''
            W (4, 8)  ->  output (32, 8)
            W (8, 8)  ->  output (32, 8)
            W (8, 3)  ->  output (32, 3)
            parameters: 139
            ''', run=True, chain=True),
        P('''The parameter count is (4 x 8 + 8) + (8 x 8 + 8) + (8 x 3 + 3) = 40 + 72 + 27 = 139. The weights were drawn with a
           spread that depends on the number of inputs, a choice called He initialisation that module 2 explains; for now it keeps
           the activations from growing or shrinking as they pass through layers. The final layer has no activation: its outputs
           are raw scores, called logits, which the loss function interprets.'''),
        WARN('''Without a nonlinear activation, stacking layers achieves nothing: XW1W2 is just X times the single matrix W1W2. A
           deep network of linear layers is a linear model with extra steps. The nonlinearity between layers is what makes depth
           useful.'''),
        H('A network is a composition of functions'),
        P('''Written out, a network with three layers is a function of a function of a function. The output for input x is the last
           layer applied to the second applied to the first, and the loss is one more function on top. This view matters for
           two reasons. It explains why the order of layers cannot be swapped, since composition is not commutative, and it is
           the structure that backpropagation exploits in lesson 3: the derivative of a composition is the product of the
           derivatives of its parts, by the chain rule.'''),
        F(r'\hat{\mathbf{y}} = f_3\bigl(f_2\bigl(f_1(\mathbf{x})\bigr)\bigr), \qquad f_\ell(\mathbf{a}) = \varphi_\ell(\mathbf{a} W_\ell + \mathbf{b}_\ell)',
          (r'f_\ell', 'layer number l as a function of its input'),
          (r'\varphi_\ell', 'that layer\'s activation function'),
          (r'\hat{\mathbf{y}}', 'the network\'s output for input x')),
        H('XOR with a hidden layer'),
        P('''Two hidden step neurons are enough to solve XOR. The first computes OR, firing when at least one input is 1; the second
           computes AND, firing only when both are. The output neuron fires when OR is on and AND is off, which is exactly XOR. The
           weights below are set by hand to show that such a network exists; lesson 3 shows how to learn weights like these.'''),
        CODE('python', '''
step = lambda z: (z > 0).astype(int)
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
W1, b1 = np.array([[1, 1], [1, 1]]), np.array([-0.5, -1.5])    # hidden unit 1: OR; hidden unit 2: AND
hidden = step(X @ W1 + b1)
output = step(hidden @ np.array([1, -1]) - 0.5)                # OR and not AND
for x, h, o in zip(X, hidden, output):
    print("input", x, "hidden", h, "output", o)
''', result='''
            input [0 0] hidden [0 0] output 0
            input [0 1] hidden [1 0] output 1
            input [1 0] hidden [1 0] output 1
            input [1 1] hidden [1 1] output 0
            ''', run=True, chain=True),
        P('''Look at the hidden column. The two inputs that should give 1, (0, 1) and (1, 0), both map to the same hidden point (1, 0);
           the negatives map to (0, 0) and (1, 1). In the hidden space the three distinct points can be separated by a line,
           which the output neuron draws. That is the general role of hidden layers: they transform the data into a representation
           in which the final, linear decision becomes easy. In networks trained on images or text, the representations found in
           this way, edges and textures, word meanings, are the features that engineers once designed by hand. Hand-set weights
           like these are rare in practice; their value here is that they can be read. A trained network finds weights that do
           the same job but are spread across many units, which is why interpreting a network needs the methods of the
           explainability lessons rather than a glance at its matrices.'''),
        H('Output layers and losses'),
        P('''A loss function turns the network's outputs and the true targets into one number to minimise. It must match what the
           output means. The pairings below are standard because each corresponds to the maximum likelihood estimate under a
           sensible model of the targets, the same principle behind linear and logistic regression.'''),
        TABLE(['Task', 'Output layer', 'Loss', 'Likelihood model'], [
            ['regression', 'one linear unit per target', 'mean squared error', 'Gaussian noise around the prediction'],
            ['binary classification', 'one sigmoid unit', 'binary cross-entropy', 'Bernoulli with probability p'],
            ['multi-class classification', 'K linear units, then softmax', 'categorical cross-entropy', 'categorical over K classes'],
        ]),
        F(r'\mathcal{L}_{\text{BCE}} = -\frac{1}{n}\sum_{i=1}^{n}\Bigl[y_i \log p_i + (1 - y_i)\log(1 - p_i)\Bigr]',
          (r'y_i', 'the true label of example i, 0 or 1'),
          (r'p_i', 'the predicted probability that example i belongs to class 1'),
          (r'n', 'the number of examples')),
        P('''Binary cross-entropy is the negative log of the probability the model assigned to what actually happened, averaged over
           examples. Predicting 0.9 for an example that turns out positive costs -log 0.9, about 0.105; predicting 0.01 costs
           -log 0.01, about 4.6. Confident mistakes are punished heavily, and a perfect prediction costs nothing.'''),
        P('''For K classes, the output layer produces K logits, and softmax turns them into probabilities that are positive and sum
           to one. Categorical cross-entropy is then the negative log probability of the true class.'''),
        F(r'\operatorname{softmax}(\mathbf{z})_k = \frac{e^{z_k}}{\sum_{j=1}^{K} e^{z_j}}, \qquad \mathcal{L}_{\text{CE}} = -\log \operatorname{softmax}(\mathbf{z})_{y}',
          (r'\mathbf{z}', 'the vector of K logits for one example'),
          (r'k', 'a class index'),
          (r'y', 'the index of the true class')),
        P('''Computed literally, softmax fails on large logits: e to the power 1,000 overflows to infinity, and infinity divided by
           infinity is not a number. Subtracting the largest logit from all of them changes nothing mathematically, because the
           common factor cancels between numerator and denominator, but keeps every exponent at or below zero.'''),
        CODE('python', '''
z = np.array([1000.0, 999.0, 995.0])
with np.errstate(over="ignore", invalid="ignore"):
    naive = np.exp(z) / np.exp(z).sum()
print("naive softmax: ", naive)
shifted = np.exp(z - z.max())
stable = shifted / shifted.sum()
print("stable softmax:", np.round(stable, 4))
print("loss if the true class is 1:", round(float(-np.log(stable[1])), 4))
''', result='''
            naive softmax:  [nan nan nan]
            stable softmax: [0.7275 0.2676 0.0049]
            loss if the true class is 1: 1.3182
            ''', run=True, chain=True),
        P('''Libraries apply this shift for you, and go further: PyTorch's cross-entropy loss takes raw logits and computes the log
           of the softmax in one numerically stable step. Passing it probabilities that have already been through a softmax is a
           common bug that silently degrades training.'''),
        H('One label or several?'),
        P('''Softmax assumes the classes are mutually exclusive: an example belongs to exactly one, and raising one probability
           lowers the others. Some tasks are not like that. A satellite image of the Senegal River valley can show rice fields,
           water and a settlement at the same time, and a support ticket can concern both a failed transfer and an account
           lock. For such multi-label problems the output layer has one sigmoid unit per label, each an independent yes or no,
           and the loss is the binary cross-entropy summed over labels. Choosing softmax there forces the network to pretend that
           only one label applies.'''),
        P('''Regression has its own choices. Squared error assumes Gaussian noise and is pulled hard by outliers, because their
           errors are squared; when a few targets are extreme, the Huber loss, quadratic near zero and linear beyond a threshold,
           limits their influence. Targets on large scales, such as prices in ouguiyas, are easier to learn when standardised
           first, with the prediction transformed back afterwards.'''),
        H('Why not squared error for classification?'),
        P('''Squared error can be applied to probabilities, but it learns badly with a sigmoid output. The gradient of the loss with
           respect to the logit z decides how strongly the weights are corrected. With cross-entropy it is simply p minus y.
           With squared error it carries an extra factor p(1 - p), the sigmoid's slope, which is tiny exactly when the network is
           confidently wrong.'''),
        F(r'\frac{\partial \mathcal{L}_{\text{BCE}}}{\partial z} = p - y, \qquad \frac{\partial \mathcal{L}_{\text{MSE}}}{\partial z} = (p - y)\,p\,(1 - p)',
          (r'z', 'the logit of one example'),
          (r'p', 'its predicted probability, the sigmoid of z'),
          (r'y', 'its true label'),
          (r'\mathcal{L}_{\text{MSE}}', 'half the squared error, (p - y) squared over 2, for one example')),
        CODE('python', '''
p, y = 0.001, 1                       # the network is confident, and wrong
print("cross-entropy gradient:", round(p - y, 4))
print("squared-error gradient:", round((p - y) * p * (1 - p), 6))
''', result='''
            cross-entropy gradient: -0.999
            squared-error gradient: -0.000998
            ''', run=True),
        P('''With cross-entropy, a confident mistake produces a strong correction; with squared error, the correction is a thousand
           times weaker, and the network can stay stuck. The pairing of sigmoid or softmax outputs with cross-entropy is not a
           convention but a necessity for efficient learning.'''),
        P('''A probability from a network is a score, not a guarantee. Networks trained long on cross-entropy are often
           overconfident: among predictions of 0.95, fewer than 95% may be right. When probabilities drive decisions, such as
           which loans to review, check their calibration on held-out data, as the classification course showed for other
           models.'''),
        H('What one hidden layer can do'),
        P('''The universal approximation theorem, proved for sigmoid activations by George Cybenko in 1989 and extended to other
           activations since, says that a network with a single hidden layer and enough units can approximate any continuous
           function on a bounded region as closely as desired. The idea can be seen directly with ReLUs: each unit adds a hinge, a
           change of slope at one point, and enough hinges trace any curve. The code builds the approximation of sin(x) on 0 to
           2 pi from k ReLU units by hand and measures the worst error.'''),
        CODE('python', '''
xs = np.linspace(0, 2 * np.pi, 1001)
for k in (4, 8, 16, 32):
    knots = np.linspace(0, 2 * np.pi, k + 1)
    values = np.sin(knots)
    slopes = np.diff(values) / np.diff(knots)
    approx = values[0] + slopes[0] * np.maximum(xs - knots[0], 0)          # first hinge
    for i in range(1, k):
        approx += (slopes[i] - slopes[i - 1]) * np.maximum(xs - knots[i], 0)  # each unit changes the slope once
    print(f"{k:2d} ReLU units: largest error {np.abs(approx - np.sin(xs)).max():.4f}")
''', result='''
             4 ReLU units: largest error 0.2105
             8 ReLU units: largest error 0.0704
            16 ReLU units: largest error 0.0188
            32 ReLU units: largest error 0.0048
            ''', run=True, chain=True),
        P('''Each doubling of the units divides the error by about four, because the error of a piecewise-linear fit shrinks with the
           square of the spacing between hinges. The theorem, however, is only an existence result. It does not say how many units
           a function needs, which can grow exponentially with the number of inputs; it does not say that gradient descent will
           find the weights; and it says nothing about how well the network will generalise to new data. In practice, deeper
           networks represent many functions with far fewer units than shallow ones, because each layer reuses the features of
           the layer before. That is why deep learning is deep.'''),
        H('Common mistakes'),
        LIST(
            'Shape mismatches between layers, usually from transposing a weight matrix.',
            'Stacking linear layers without activations and expecting more than a linear model.',
            'Applying softmax before a loss that expects logits, or computing softmax without the max shift.',
            'Using squared error with sigmoid outputs for classification.',
            'Reading the universal approximation theorem as a promise that any network will learn any function.',
        ),
        EX('ex1', 'Count parameters and shapes',
           'Trace a forward pass and count the parameters.',
           '''A network maps 10 input features through hidden layers of 32 and 16 ReLU units to 4 output logits. Using the layer
              sizes in the starter, print for each layer the shape of its weight matrix and the shape of its output for a batch of
              64 examples, then the total number of weights and biases. Build the arrays with zeros; only the shapes matter.''',
           solution='''
import numpy as np

sizes = [10, 32, 16, 4]
A, total = np.zeros((64, sizes[0])), 0
for d_in, d_out in zip(sizes[:-1], sizes[1:]):
    W, b = np.zeros((d_in, d_out)), np.zeros(d_out)
    A = A @ W + b
    total += W.size + b.size
    print(W.shape, A.shape)
print(total)
''',
           expected='''
            (10, 32) (64, 32)
            (32, 16) (64, 16)
            (16, 4) (64, 4)
            948
            ''',
           hint='A layer from d_in to d_out has a weight matrix of shape (d_in, d_out) and d_out biases.',
           hints=['Loop over zip(sizes[:-1], sizes[1:]).', 'Add W.size + b.size to the total in each layer.'],
           checks=['zip(sizes[:-1], sizes[1:])', 'W.size + b.size'],
           starter='''
import numpy as np

sizes = [10, 32, 16, 4]
''',
           explanation='''The layers hold 10 x 32 + 32 = 352, 32 x 16 + 16 = 528 and 16 x 4 + 4 = 68 parameters, 948 in total;
              the batch size, 64, appears in every output shape but in no parameter count.'''),
        EX('ex2', 'Stable softmax and cross-entropy',
           'Compute class probabilities and the loss from logits.',
           '''The starter defines logits for three examples and four classes, and the true class of each. Write a numerically
              stable softmax that works on each row, compute the average cross-entropy over the three examples, and print the
              probabilities rounded to 3 decimals and the loss rounded to 4.''',
           solution='''
import numpy as np

logits = np.array([[2.0, 1.0, 0.1, -1.0],
                   [0.5, 2.5, 0.0, 0.0],
                   [800.0, 805.0, 790.0, 801.0]])
targets = np.array([0, 1, 3])
shifted = np.exp(logits - logits.max(axis=1, keepdims=True))
probs = shifted / shifted.sum(axis=1, keepdims=True)
loss = -np.log(probs[np.arange(len(targets)), targets]).mean()
print(np.round(probs, 3))
print(round(float(loss), 4))
''',
           expected='''
            [[0.638 0.235 0.095 0.032]
             [0.104 0.77  0.063 0.063]
             [0.007 0.976 0.    0.018]]
            1.5787
            ''',
           hint="Subtract each row's maximum with logits.max(axis=1, keepdims=True) before exponentiating.",
           hints=['Normalise by the row sums, again with keepdims=True.',
                  'probs[np.arange(3), targets] picks the probability of each true class.'],
           checks=['logits.max(axis=1, keepdims=True)', 'np.arange(len(targets)), targets'],
           starter='''
import numpy as np

logits = np.array([[2.0, 1.0, 0.1, -1.0],
                   [0.5, 2.5, 0.0, 0.0],
                   [800.0, 805.0, 790.0, 801.0]])
targets = np.array([0, 1, 3])
''',
           explanation='''The third row would overflow without the shift. Its true class, 3, has a logit four below the largest, so
              its probability is small and that example contributes most of the loss.'''),
        SUMMARY(
            'A layer computes an activation of XW + b; shapes chain from layer to layer and the batch size passes through.',
            'Hidden layers transform inputs into representations where a linear decision works, as XOR shows.',
            'Pair outputs and losses: linear with squared error, sigmoid with binary cross-entropy, softmax with cross-entropy.',
            'Compute softmax with the max shift; cross-entropy keeps strong gradients when predictions are confidently wrong.',
            'One hidden layer can approximate any continuous function, but the theorem promises neither size nor learnability.',
        ),
    ])


NET = '''
import numpy as np
from sklearn.datasets import make_moons

X, y = make_moons(n_samples=600, noise=0.25, random_state=0)
y = y.reshape(-1, 1)
order = np.random.default_rng(0).permutation(len(X))
train, val = order[:400], order[400:]                 # 400 examples to learn from, 200 held out


def init(hidden=16, seed=0):
    rng = np.random.default_rng(seed)
    return {"W1": rng.normal(0, np.sqrt(1 / 2), (2, hidden)), "b1": np.zeros((1, hidden)),
            "W2": rng.normal(0, np.sqrt(1 / hidden), (hidden, 1)), "b2": np.zeros((1, 1))}


def forward(p, X):
    H = np.tanh(X @ p["W1"] + p["b1"])                # hidden layer: tanh
    P = 1 / (1 + np.exp(-(H @ p["W2"] + p["b2"])))   # output: sigmoid probability
    return H, P


def bce(P, y):
    P = np.clip(P, 1e-12, 1 - 1e-12)
    return float(-np.mean(y * np.log(P) + (1 - y) * np.log(1 - P)))


def backward(p, X, y):
    H, P = forward(p, X)
    d2 = (P - y) / len(X)                             # dL/dz at the output, per example
    grads = {"W2": H.T @ d2, "b2": d2.sum(axis=0, keepdims=True)}
    d1 = (d2 @ p["W2"].T) * (1 - H ** 2)              # back through W2, then through tanh
    grads["W1"] = X.T @ d1
    grads["b1"] = d1.sum(axis=0, keepdims=True)
    return grads
'''

L3 = lesson(
    'dl-l3', 'Backpropagation', 'dl-m1',
    objectives=[
        'Apply the chain rule on a computational graph to obtain the gradient of every input',
        'Derive backpropagation for a two-layer network in matrix form and implement it in NumPy',
        'Verify analytic gradients against finite differences before trusting them',
        'Train with gradient descent, monitor validation loss, and diagnose learning rates and vanishing gradients',
    ],
    prerequisites=['Lessons 1 and 2 of this course', 'Mathematics for Machine Learning: derivatives, gradients and gradient descent'],
    references=[
        ('nielsen-nndl', 'Chapter 2: how the backpropagation algorithm works'),
        ('dl-book', 'Section 6.5: back-propagation and other differentiation algorithms'),
        ('cs231n-backprop', 'Backpropagation, intuitions'),
        ('sklearn-toy', 'make_moons'),
    ],
    blocks=[
        P('''A network learns by adjusting its weights to reduce the loss, and to know which way to adjust each weight it needs the
           derivative of the loss with respect to that weight. A small image classifier has millions of weights. Estimating each
           derivative by nudging one weight and re-running the network would need millions of forward passes per step.
           Backpropagation computes all of them in a single backward pass that costs about as much as the forward pass. The
           algorithm, popularised for neural networks by David Rumelhart, Geoffrey Hinton and Ronald Williams in 1986, is what
           made training hidden layers practical, and it is what PyTorch's autograd performs automatically in module 2.'''),
        H('The chain rule on a graph'),
        P('''Any computation can be drawn as a graph of simple operations. Take f = (ab + c) squared, computed in steps: u = ab, then
           v = u + c, then f = v squared. The forward pass computes the values from the inputs up. The backward pass starts from
           the end, where the derivative of f with respect to itself is 1, and moves down, multiplying at each node by the local
           derivative of that operation. That is the chain rule, applied one node at a time.'''),
        F(r'\frac{\partial f}{\partial a} = \frac{\partial f}{\partial v}\cdot\frac{\partial v}{\partial u}\cdot\frac{\partial u}{\partial a} = 2v \cdot 1 \cdot b',
          (r'u = ab', 'the first intermediate value'),
          (r'v = u + c', 'the second intermediate value'),
          (r'f = v^2', 'the output')),
        CODE('python', '''
a, b, c = 2.0, -3.0, 10.0
u = a * b                 # forward pass
v = u + c
f = v ** 2
df_dv = 2 * v             # backward pass: local derivative of v**2
df_du = df_dv * 1         # v = u + c passes the gradient through unchanged
df_dc = df_dv * 1
df_da = df_du * b         # u = a * b sends each input the other one, times the gradient
df_db = df_du * a
print("values:   ", u, v, f)
print("gradients:", df_da, df_db, df_dc)
h = 1e-6
print("check df/da numerically:", round((((a + h) * b + c) ** 2 - f) / h, 3))
''', result='''
            values:    -6.0 4.0 16.0
            gradients: -24.0 16.0 8.0
            check df/da numerically: -24.0
            ''', run=True),
        P('''Two local rules cover most of what a network does. An addition passes the incoming gradient unchanged to each of its
           inputs. A multiplication sends each input the incoming gradient times the other input. A function such as tanh multiplies
           the incoming gradient by its own derivative at the value computed in the forward pass, which is why the forward values
           must be kept in memory until the backward pass has used them: that storage is the main memory cost of training.'''),
        H('Backpropagation through a two-layer network'),
        P('''The network of this lesson has 2 inputs, a hidden layer of 16 tanh units and one sigmoid output, trained with binary
           cross-entropy. Its forward pass, for a batch X of n examples, is:'''),
        F(r'H = \tanh(XW_1 + \mathbf{b}_1), \qquad P = \sigma(HW_2 + b_2), \qquad \mathcal{L} = \operatorname{BCE}(P, Y)',
          (r'X', 'the n by 2 input batch'),
          (r'W_1, \mathbf{b}_1', "the hidden layer's 2 by 16 weights and 16 biases"),
          (r'H', 'the n by 16 hidden activations'),
          (r'W_2, b_2', "the output layer's 16 by 1 weights and its bias"),
          (r'P', 'the n predicted probabilities'),
          (r'Y', 'the n true labels')),
        P('''Lesson 2 showed that sigmoid and cross-entropy combine into a simple gradient at the output logit: the prediction minus
           the label, here divided by n because the loss is an average. Every other gradient follows by the two local rules. The
           output weights receive the hidden activations times that error; the error flows back through W2 to the hidden units,
           is multiplied by the tanh derivative, 1 minus H squared, and finally reaches W1 through the inputs.'''),
        F(r'\delta_2 = \frac{P - Y}{n}, \quad \frac{\partial \mathcal{L}}{\partial W_2} = H^{\top}\delta_2, \quad \delta_1 = (\delta_2 W_2^{\top}) \odot (1 - H^{2}), \quad \frac{\partial \mathcal{L}}{\partial W_1} = X^{\top}\delta_1',
          (r'\delta_2', 'the n by 1 error at the output logits'),
          (r'\delta_1', 'the n by 16 error at the hidden pre-activations'),
          (r'\odot', 'elementwise multiplication'),
          (r'H^{\top}, X^{\top}', "transposes, which sum each weight's contributions over the batch")),
        TABLE(['Array', 'Shape', 'Gradient', 'Shape'], [
            ['X', 'n x 2', 'dL/dW1 = X^T delta1', '2 x 16, same as W1'],
            ['H', 'n x 16', 'dL/dW2 = H^T delta2', '16 x 1, same as W2'],
            ['delta1', 'n x 16', 'dL/db1 = column sums of delta1', '1 x 16, same as b1'],
            ['delta2', 'n x 1', 'dL/db2 = sum of delta2', '1 x 1, same as b2'],
        ]),
        P('''A useful check while deriving: every gradient has exactly the shape of the parameter it belongs to. The code below
           defines the data, the network and both passes; the data are 600 points of two interleaving half-moons generated by
           scikit-learn, of which 400 are used for training and 200 held out for validation.'''),
        CODE('python', NET, result='', run=True, chain=True),
        H('Check the gradients before trusting them'),
        P('''A backward pass with a wrong sign or a missing transpose still produces numbers, and training may even seem to work for
           a while. The defence is gradient checking: estimate each derivative with a central difference, nudging one parameter by
           a small h either way, and compare with the analytic gradient. The relative error, the size of the difference divided by
           the size of the two together, should be tiny, below about 1e-7 in double precision.'''),
        F(r'\frac{\partial \mathcal{L}}{\partial \theta} \approx \frac{\mathcal{L}(\theta + h) - \mathcal{L}(\theta - h)}{2h}, \qquad \text{relative error} = \frac{\lVert g_{\text{num}} - g \rVert}{\lVert g_{\text{num}} + g \rVert}',
          (r'\theta', 'one parameter, all others held fixed'),
          (r'h', 'a small step, here 1e-5'),
          (r'g, g_{\text{num}}', 'the analytic and numerical gradients')),
        CODE('python', '''
p = init()
analytic = backward(p, X[train], y[train])["W1"]
numeric = np.zeros_like(p["W1"])
h = 1e-5
for i in range(p["W1"].shape[0]):
    for j in range(p["W1"].shape[1]):
        p["W1"][i, j] += h
        up = bce(forward(p, X[train])[1], y[train])
        p["W1"][i, j] -= 2 * h
        down = bce(forward(p, X[train])[1], y[train])
        p["W1"][i, j] += h                                # restore
        numeric[i, j] = (up - down) / (2 * h)
relative = np.linalg.norm(numeric - analytic) / np.linalg.norm(numeric + analytic)
print("relative error below 1e-7:", relative < 1e-7)
''', result='''
            relative error below 1e-7: True
            ''', run=True, chain=True),
        P('''The analytic gradient of all 32 weights of W1 agrees with the numerical estimate. Gradient checking is slow, two forward
           passes per parameter, so it is run once, on a small network and batch, while developing; it is never part of training.
           Libraries such as PyTorch provide the same check as torch.autograd.gradcheck for custom operations. A failed check
           usually points at one array: compare the gradients layer by layer, starting from the output, to find where they first
           disagree.'''),
        H('Training with gradient descent'),
        P('''With correct gradients, training is a loop: compute the gradient on the training data, move every parameter a small
           step against it, repeat. The step size is the learning rate.'''),
        F(r'\theta \leftarrow \theta - \eta\,\nabla_{\theta}\mathcal{L}',
          (r'\theta', 'all parameters of the network'),
          (r'\eta', 'the learning rate'),
          (r'\nabla_{\theta}\mathcal{L}', 'the gradient of the training loss')),
        CODE('python', '''
import matplotlib.pyplot as plt

p = init()
for epoch in range(3001):
    grads = backward(p, X[train], y[train])
    for name in p:
        p[name] -= 0.5 * grads[name]
    if epoch % 1000 == 0:
        print(f"epoch {epoch:4d}  train loss {bce(forward(p, X[train])[1], y[train]):.4f}  "
              f"validation loss {bce(forward(p, X[val])[1], y[val]):.4f}")
accuracy = lambda X_, y_: float(((forward(p, X_)[1] > 0.5) == y_).mean())
print("train accuracy", accuracy(X[train], y[train]), " validation accuracy", accuracy(X[val], y[val]))

gx, gy = np.meshgrid(np.linspace(-2, 3, 200), np.linspace(-1.5, 2, 200))
grid_prob = forward(p, np.c_[gx.ravel(), gy.ravel()])[1].reshape(gx.shape)
fig, ax = plt.subplots(figsize=(6.5, 4.5))
ax.contourf(gx, gy, grid_prob, levels=[0, 0.5, 1], colors=["#FBE3D6", "#D6E6F4"])
ax.contour(gx, gy, grid_prob, levels=[0.5], colors="#1F2937", linewidths=1.5)
for label, color, marker in [(1, "#0072B2", "o"), (0, "#D55E00", "s")]:
    mask = y[val, 0] == label
    ax.scatter(*X[val][mask].T, s=16, color=color, marker=marker, label=f"validation, class {label}")
ax.set(xlabel="x1", ylabel="x2", title="A curved boundary learned by backpropagation")
ax.legend(loc="lower left")
''', result='''
            epoch    0  train loss 0.5426  validation loss 0.5436
            epoch 1000  train loss 0.1402  validation loss 0.1913
            epoch 2000  train loss 0.1325  validation loss 0.1826
            epoch 3000  train loss 0.1296  validation loss 0.1797
            train accuracy 0.9425  validation accuracy 0.925
            ''', run=True, chain=True, figure='dl-moons-boundary'),
        FIG('dl-moons-boundary', 'A plot of two interleaving half-moon shapes of validation points: blue circles form an arc opening upwards in the lower right, vermilion squares an arc opening downwards in the upper left. A dark curved line separates a light-blue region from a light-vermilion region, bending between the two arcs; a handful of points near the tips of the arcs fall on the wrong side.',
            '''The hidden layer lets the network bend its decision boundary around the moons. The points are the 200 held-out examples, which the network never trained on.'''),
        P('''Both losses fall quickly and then level off, with the validation loss above the training loss, as expected for data the
           network has not seen; the accuracies differ by under two percentage points, so there is no sign of serious overfitting
           at this size. The boundary is curved, something no single neuron could draw, and the remaining errors sit where the two
           noisy moons overlap. Always monitor a held-out set while training: a training loss that keeps falling while the
           validation loss rises is the signature of overfitting that module 2 learns to control.'''),
        H('Why the weights start random'),
        P('''The network was initialised with random weights, and this is not a detail. If every hidden unit started with the same
           weights, every unit would compute the same activation, receive the same gradient and make the same update, forever:
           sixteen units would behave as one. Random initialisation breaks that symmetry. The code starts all weights at 0.1,
           trains for 500 epochs, and checks whether the hidden units ever became different.'''),
        CODE('python', '''
q = {name: np.full_like(value, 0.1) for name, value in init().items()}
for epoch in range(500):
    grads = backward(q, X[train], y[train])
    for name in q:
        q[name] -= 0.5 * grads[name]
print("all 16 hidden units still identical:", bool(np.allclose(q["W1"], q["W1"][:, :1])))
print("training loss", round(bce(forward(q, X[train])[1], y[train]), 4))
''', result='''
            all 16 hidden units still identical: True
            training loss 0.2792
            ''', run=True, chain=True),
        P('''The sixteen columns of W1 are still identical after 500 epochs, so the network can draw only what one hidden unit can,
           and its training loss of 0.279 after 500 epochs is worse than the 0.210 the randomly initialised network reached in
           300 epochs with the same learning rate, below. How large the random weights should be is the
           subject of initialisation schemes in module 2; here, the spread of one over the square root of the number of inputs
           keeps the tanh units in their responsive range.'''),
        H('Batches, mini-batches and epochs'),
        P('''This lesson computed each gradient on all 400 training examples at once, full-batch gradient descent. Real training sets
           have millions of examples, and computing an exact gradient for every step would be far too slow. Stochastic gradient
           descent instead estimates the gradient from a small random mini-batch, commonly 32 to 512 examples, and takes a step;
           one pass through all the mini-batches is an epoch. The estimate is noisy, but it is cheap, many steps fit in the time
           of one exact gradient, and the noise even helps the optimiser escape poor regions. Mini-batches also bound memory,
           since only one batch's activations are kept for the backward pass. Module 2 uses mini-batches throughout.'''),
        H('Choosing the learning rate'),
        P('''The learning rate is the most important setting in gradient descent. Too small, and training crawls; too large, and
           each step overshoots the minimum, so the loss oscillates or grows. The code trains the same network for 300 epochs
           with four learning rates.'''),
        CODE('python', '''
for lr in (0.05, 0.5, 5.0, 50.0):
    q = init()
    for epoch in range(300):
        grads = backward(q, X[train], y[train])
        for name in q:
            q[name] -= lr * grads[name]
    print(f"learning rate {lr:5}: training loss after 300 epochs {bce(forward(q, X[train])[1], y[train]):.4f}")
''', result='''
            learning rate  0.05: training loss after 300 epochs 0.2945
            learning rate   0.5: training loss after 300 epochs 0.2103
            learning rate   5.0: training loss after 300 epochs 0.1447
            learning rate  50.0: training loss after 300 epochs 8.8970
            ''', run=True, chain=True),
        P('''Up to a point, a larger rate gets further in the same number of steps; at 50 the steps overshoot so badly that the loss
           ends far above its starting value of about 0.69. The best rate depends on the network, the data and the loss, and it
           is usually found by trying values spaced by factors of three or ten. Module 2 adds optimisers that adapt the step for
           each parameter, which makes the choice less delicate but never irrelevant.'''),
        H('Why depth makes gradients fragile'),
        P('''Backpropagation multiplies by one activation derivative per layer. With sigmoid units, each factor is at most 0.25, so
           the gradient reaching the first layers of a deep network can be vanishingly small: those layers barely learn. The code
           builds an eight-layer network of 32 units, sends a batch through it, and measures the size of each layer's weight
           gradient, first with sigmoid units and then with ReLU.'''),
        CODE('python', '''
def layer_gradient_norms(act, dact, layers=8, width=32, seed=0):
    rng = np.random.default_rng(seed)
    A = [rng.normal(size=(64, width))]
    Ws = [rng.normal(0, np.sqrt(1 / width), (width, width)) for _ in range(layers)]
    Zs = []
    for W in Ws:
        Zs.append(A[-1] @ W)
        A.append(act(Zs[-1]))
    G, norms = np.ones_like(A[-1]) / 64, []
    for W, Z, A_in in zip(reversed(Ws), reversed(Zs), reversed(A[:-1])):
        G = G * dact(Z)                          # through the activation
        norms.append(np.linalg.norm(A_in.T @ G))  # this layer's weight gradient
        G = G @ W.T                              # on to the layer below
    return [f"{n:.1e}" for n in reversed(norms)]


sigmoid = lambda z: 1 / (1 + np.exp(-z))
print("sigmoid, first to last layer:", layer_gradient_norms(sigmoid, lambda z: sigmoid(z) * (1 - sigmoid(z))))
print("ReLU,    first to last layer:", layer_gradient_norms(lambda z: np.maximum(z, 0), lambda z: (z > 0).astype(float)))
''', result='''
            sigmoid, first to last layer: ['1.9e-05', '3.7e-04', '1.9e-03', '9.7e-03', '3.9e-02', '1.7e-01', '8.3e-01', '4.1e+00']
            ReLU,    first to last layer: ['7.5e-01', '1.4e+00', '2.8e+00', '2.1e+00', '1.9e+00', '2.1e+00', '2.1e+00', '2.3e+00']
            ''', run=True, chain=True),
        P('''With sigmoid units, the gradient at the first layer is about five orders of magnitude smaller than at the last: the early
           layers are effectively frozen. With ReLU, the gradients stay within a factor of a few across all eight layers. This is
           the vanishing gradient problem, and the reason deep networks were hard to train before ReLU, careful initialisation,
           normalisation layers and residual connections, the tools of modules 2 and 3. The opposite failure, exploding
           gradients, occurs when the factors exceed one and the products grow without bound, a particular risk for the recurrent
           networks of module 4.'''),
        H('From this lesson to autograd'),
        P('''Everything in the backward function was derived by hand for one architecture. Automatic differentiation generalises it:
           each operation records itself on a graph during the forward pass, together with its local derivative rule, and the
           backward pass walks the graph in reverse applying the chain rule, exactly as in the first example of this lesson.
           PyTorch's autograd does this for any network built from its operations, which is why changing an architecture does not
           require deriving new gradients. Knowing what it does lets you reason about its memory use, its failures, and the
           gradients you inspect when training goes wrong.'''),
        H('Common mistakes'),
        LIST(
            'Forgetting to divide by the batch size in the gradient when the loss is an average, which scales the learning rate.',
            'Using the post-activation instead of the pre-activation, or vice versa, in an activation derivative.',
            'Skipping gradient checks on hand-written or custom backward passes.',
            'Judging training only by the training loss, without a held-out validation set.',
            'Raising the learning rate until training diverges, then blaming the architecture.',
        ),
        EX('ex1', 'Backward through one neuron',
           'Compute the gradients of a sigmoid neuron with cross-entropy.',
           '''A single sigmoid neuron with weights w = [0.5, -0.25] and bias b = 0.1 sees the three examples in the starter. Compute
              the predicted probabilities, then the gradients of the average binary cross-entropy with respect to w and b, using
              dL/dz = (p - y) / n for each example. Print the gradient of w rounded to 4 decimals and the gradient of b rounded to
              4.''',
           solution='''
import numpy as np

X = np.array([[1.0, 2.0], [2.0, 0.5], [-1.0, 1.5]])
y = np.array([1.0, 0.0, 1.0])
w, b = np.array([0.5, -0.25]), 0.1
p = 1 / (1 + np.exp(-(X @ w + b)))
dz = (p - y) / len(X)
grad_w = X.T @ dz
grad_b = dz.sum()
print(np.round(grad_w, 4))
print(round(float(grad_b), 4))
''',
           expected='''
            [ 0.5539 -0.538 ]
            -0.1445
            ''',
           hint='The gradient of the weights is the inputs, transposed, times the error at z.',
           hints=['dz = (p - y) / len(X) has one entry per example.', 'grad_w = X.T @ dz and grad_b = dz.sum().'],
           checks=['(p - y) / len(X)', 'X.T @ dz'],
           starter='''
import numpy as np

X = np.array([[1.0, 2.0], [2.0, 0.5], [-1.0, 1.5]])
y = np.array([1.0, 0.0, 1.0])
w, b = np.array([0.5, -0.25]), 0.1
''',
           explanation='''Each example pushes the weights in the direction of its input, scaled by how wrong the prediction was; the
              gradient is the average of those pushes, and gradient descent moves against it.'''),
        EX('ex2', 'Gradient check a linear model',
           'Verify an analytic gradient with central differences.',
           '''The loss L(w) = mean((Xw - y)^2) has gradient 2 X^T (Xw - y) / n. For the data and w in the starter, compute the
              analytic gradient and a numerical one with central differences, h = 1e-6, one coordinate at a time. Print the
              analytic gradient rounded to 4 decimals and whether the relative error is below 1e-7.''',
           solution='''
import numpy as np

rng = np.random.default_rng(3)
X = rng.normal(size=(20, 3))
y = rng.normal(size=20)
w = np.array([0.2, -0.1, 0.4])


def loss(w):
    return np.mean((X @ w - y) ** 2)


analytic = 2 * X.T @ (X @ w - y) / len(X)
numeric, h = np.zeros(3), 1e-6
for i in range(3):
    step = np.zeros(3)
    step[i] = h
    numeric[i] = (loss(w + step) - loss(w - step)) / (2 * h)
print(np.round(analytic, 4))
print(np.linalg.norm(numeric - analytic) / np.linalg.norm(numeric + analytic) < 1e-7)
''',
           expected='''
            [ 0.2781 -0.7681  1.1856]
            True
            ''',
           hint='Nudge one coordinate of w at a time by +h and -h.',
           hints=['Build step = np.zeros(3) and set step[i] = h.',
                  'The relative error divides the norm of the difference by the norm of the sum.'],
           checks=['(loss(w + step) - loss(w - step)) / (2 * h)', '2 * X.T @ (X @ w - y) / len(X)'],
           starter='''
import numpy as np

rng = np.random.default_rng(3)
X = rng.normal(size=(20, 3))
y = rng.normal(size=20)
w = np.array([0.2, -0.1, 0.4])


def loss(w):
    return np.mean((X @ w - y) ** 2)
''',
           explanation='''The two gradients agree to many decimal places, the same check that validated the network's backward pass,
              applied to a model whose gradient you could also derive on paper.'''),
        SUMMARY(
            'Backpropagation applies the chain rule node by node, from the loss back to every parameter, in one pass.',
            'Additions pass gradients through; multiplications send each input the other input times the gradient.',
            "For sigmoid with cross-entropy, the output error is P minus Y; every gradient has its parameter's shape.",
            'Check analytic gradients with central differences; monitor validation loss; tune the learning rate by factors.',
            'Products of small activation slopes make gradients vanish in deep sigmoid networks; ReLU keeps them alive.',
        ),
    ])

LESSONS = [L1, L2, L3]

QUIZ = quiz('dl-m1-quiz', 'Module 1 quiz: neural networks from first principles', 'dl-m1', difficulty='Advanced', minutes=12,
            questions=[
    Q('mcq', 'A neuron computes z = w . x + b and outputs a = phi(z). What does the set of inputs with z = 0 form?',
      ['A single point', 'A hyperplane perpendicular to w', 'A circle around b', 'The whole input space'], 1,
      '''w . x + b = 0 is a linear boundary with normal vector w.''',
      ('nielsen-nndl', 'Chapter 1: perceptrons')),
    Q('scenario', 'A perceptron is trained on data that no straight line can separate. What happens?',
      ['It converges to the best line', 'It keeps making mistakes and never settles', 'It learns a curved boundary', 'It raises an error'], 1,
      '''The convergence theorem requires linear separability; otherwise corrections undo each other.''',
      ('nielsen-nndl', 'Chapter 1: perceptrons')),
    Q('code-output', 'What does this print?',
      ['0.5', '0.25', '1.0', '0.0'], 1,
      '''sigma(0) = 0.5, so the slope is 0.5 x 0.5 = 0.25, the sigmoid's maximum slope.''',
      ('dl-book', 'Section 6.3: hidden units'),
      code='''
        import numpy as np
        s = 1 / (1 + np.exp(-0.0))
        print(s * (1 - s))
        ''', lang='python'),
    Q('mcq', 'Why does a network of several linear layers with no activations learn nothing a single linear layer cannot?',
      ['The weights cancel', 'A product of matrices is itself one matrix', 'Gradients vanish', 'The bias is lost'], 1,
      '''XW1W2 equals X times the single matrix W1W2.''',
      ('d2l', 'Multilayer perceptrons')),
    Q('scenario', 'A sigmoid output is trained with squared error, and the network is confidently wrong on many examples. Why does it learn slowly?',
      ['The learning rate is too high', 'The gradient includes p(1 - p), which is tiny when p is near 0 or 1', 'Squared error has no gradient', 'The bias is missing'], 1,
      '''Cross-entropy's gradient p - y has no such factor.''',
      ('dl-book', 'Section 6.2: cost functions')),
    Q('mcq', 'Why subtract the largest logit before computing softmax?',
      ['To make probabilities sum to one', 'To avoid overflow without changing the result', 'To make the loss smaller', 'To speed up training'], 1,
      '''The common factor cancels; exponents stay at or below zero.''',
      ('d2l', 'Softmax implementation')),
    Q('multiple-answer', '''Which does the universal approximation theorem guarantee? (1) A one-hidden-layer network can approximate a
       continuous function on a bounded region (2) A small number of units suffices (3) Gradient descent will find the weights
       (4) The network will generalise''',
      ['1 only', '1 and 2', '1, 3 and 4', 'All four'], 0,
      '''It is an existence result about representation only.''',
      ('nielsen-nndl', 'Chapter 4: universality caveats')),
    Q('mcq', 'In backpropagation, what does a multiplication node u = a x b send back to a?',
      ['The incoming gradient', 'The incoming gradient times b', 'The incoming gradient times a', 'Zero'], 1,
      '''Each input of a product receives the other input times the upstream gradient.''',
      ('cs231n-backprop', 'Patterns in backward flow')),
    Q('true-false', 'True or false: a correct gradient for a weight matrix always has the same shape as that matrix.',
      ['True', 'False'], 0,
      '''Each parameter has one partial derivative.''',
      ('nielsen-nndl', 'Chapter 2: the four fundamental equations')),
    Q('scenario', 'Training loss keeps falling while validation loss has started to rise. What is happening?',
      ['Underfitting', 'Overfitting', 'Vanishing gradients', 'A bug in softmax'], 1,
      '''The network is fitting noise in the training data.''',
      ('dl-book', 'Chapter 7: regularization')),
    Q('mcq', 'In a deep network with sigmoid hidden units, why do the first layers learn slowly?',
      ['They have fewer weights', 'Their gradients are products of many slopes of at most 0.25', 'They see less data', 'Their learning rate is lower'], 1,
      '''Repeated small factors shrink the gradient geometrically: vanishing gradients.''',
      ('dl-book', 'Section 8.2: challenges in neural network optimization')),
    Q('mcq', 'What is gradient checking for?',
      ['Speeding up training', 'Verifying an analytic gradient against finite differences', 'Choosing the learning rate', 'Preventing overfitting'], 1,
      '''It catches bugs in backward passes; it is far too slow for training.''',
      ('cs231n-backprop', 'Gradient checks')),
])
