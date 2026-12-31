"""Deep Learning, lessons 5 and 6 (module 2): PyTorch, initialisation and generalisation.
Every example runs in the DL environment (PyTorch on CPU). Imported by dl_m2."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, F, FIG, EX, lesson

DIGITS = '''
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.datasets import load_digits

torch.manual_seed(0)
digits = load_digits()                                   # 1,797 images of 8 x 8 pixels, bundled with scikit-learn
X, y = digits.data.astype(np.float32), digits.target
order = np.random.default_rng(0).permutation(len(X))
train_idx, val_idx = order[:1200], order[1200:]

mean, std = X[train_idx].mean(axis=0), X[train_idx].std(axis=0)
std[std == 0] = 1.0                                      # pixels that never vary in training: leave them unscaled
X_all = torch.tensor((X - mean) / std)
y_all = torch.tensor(y)
X_train, y_train = X_all[train_idx], y_all[train_idx]
X_val, y_val = X_all[val_idx], y_all[val_idx]
'''

TRAIN = '''
def make_model():
    return nn.Sequential(nn.Linear(64, 128), nn.ReLU(), nn.Linear(128, 10))


def train(seed=0, epochs=20, report=True):
    torch.manual_seed(seed)                              # seeds the weight initialisation
    model = make_model()
    loader = DataLoader(TensorDataset(X_train, y_train), batch_size=64, shuffle=True,
                        generator=torch.Generator().manual_seed(seed))   # seeds the shuffling
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.CrossEntropyLoss()                      # takes raw logits
    for epoch in range(1, epochs + 1):
        model.train()
        total, count = 0.0, 0
        for xb, yb in loader:
            optimizer.zero_grad()                        # 1. clear old gradients
            loss = loss_fn(model(xb), yb)                # 2. forward pass and loss
            loss.backward()                              # 3. backward pass
            optimizer.step()                             # 4. update the weights
            total, count = total + loss.item() * len(xb), count + len(xb)
        if report and epoch % 5 == 0:
            model.eval()                                 # 5. evaluate without dropout or gradient tracking
            with torch.no_grad():
                logits = model(X_val)
                val_loss = loss_fn(logits, y_val).item()
                accuracy = (logits.argmax(dim=1) == y_val).float().mean().item()
            print(f"epoch {epoch:2d}  train loss {total / count:.4f}  validation loss {val_loss:.4f}  accuracy {accuracy:.3f}")
    return model
'''

L5 = lesson(
    'dl-l5', 'PyTorch: Tensors, Autograd and the Training Loop', 'dl-m2',
    objectives=[
        'Create and manipulate tensors, and move data between NumPy and PyTorch safely',
        'Use autograd to compute gradients, and explain gradient accumulation and no_grad',
        'Define networks with nn.Module, load data with DataLoader, and write the standard training loop',
        'Make training reproducible, separate training and evaluation modes, and save and reload models',
    ],
    prerequisites=['Lessons 1 to 4 of this course'],
    references=[
        ('torch-intro', 'Learn the basics: tensors, datasets, models'),
        ('torch-autograd', 'Automatic differentiation with torch.autograd'),
        ('torch-buildmodel', 'Build the neural network'),
        ('torch-optimization', 'Optimizing model parameters: the training loop'),
        ('torch-reproducibility', 'Reproducibility'),
        ('torch-saving', 'Saving and loading models'),
    ],
    blocks=[
        P('''Module 1 built networks by hand, deriving every gradient. PyTorch does the bookkeeping: it stores data in tensors that
           can live on a CPU or a GPU, records the operations applied to them, computes gradients automatically, and provides
           layers, losses, optimisers and data loaders. The concepts are the ones you already know; this lesson maps each to its
           PyTorch form, then trains a classifier for handwritten digits with the training loop that every later lesson reuses.
           All examples run on a CPU in seconds.'''),
        WARN('''PyTorch is a large install. Create a separate virtual environment and install the CPU build following the
           selector on pytorch.org; a GPU is not needed for this course. Each example below starts a Python process that imports
           PyTorch, which takes several seconds.'''),
        H('Tensors'),
        P('''A tensor is PyTorch's array: like a NumPy array, it has a shape and a data type, supports broadcasting and vectorised
           arithmetic, and can be indexed and reshaped. Unlike NumPy arrays, tensors can track gradients and can be moved to a GPU
           with .to("cuda"). Neural networks use 32-bit floats by default, half the memory of NumPy's 64-bit default, which is why
           data converted from NumPy is usually cast with astype(np.float32) or .float().'''),
        CODE('python', '''
import numpy as np
import torch

a = torch.tensor([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
print(a.shape, a.dtype)
print(a.mean(dim=0), a @ a.T)

array = np.ones(3)
shared = torch.from_numpy(array)          # shares memory with the NumPy array
copied = torch.tensor(array)              # makes an independent copy
array[0] = 99
print(shared, copied)
''', result='''
            torch.Size([2, 3]) torch.float32
            tensor([2.5000, 3.5000, 4.5000]) tensor([[14., 32.],
                    [32., 77.]])
            tensor([99.,  1.,  1.], dtype=torch.float64) tensor([1., 1., 1.], dtype=torch.float64)
            ''', run=True, env='DL'),
        P('''torch.from_numpy avoids copying large arrays, but the tensor and the array then share their memory, so changing one
           changes the other; torch.tensor always copies. Both kept NumPy's 64-bit type, shown as float64. Knowing which you have
           prevents a class of bugs in which data changes unexpectedly between preprocessing and training.'''),
        H('Autograd'),
        P('''Mark a tensor with requires_grad=True and PyTorch records every operation applied to it in a graph. Calling backward()
           on a scalar result walks that graph in reverse, applying the chain rule exactly as lesson 3 did by hand, and stores each
           gradient in the .grad attribute of the tensors that required it. The example repeats lesson 3's first computation.'''),
        CODE('python', '''
import torch

a = torch.tensor(2.0, requires_grad=True)
b = torch.tensor(-3.0, requires_grad=True)
c = torch.tensor(10.0, requires_grad=True)
f = (a * b + c) ** 2
f.backward()
print(f.item(), a.grad.item(), b.grad.item(), c.grad.item())

w = torch.tensor(1.0, requires_grad=True)
for _ in range(3):
    (w * 2).backward()                    # gradients add up across backward calls
print("accumulated:", w.grad.item())

with torch.no_grad():                     # no graph is recorded inside this block
    z = w * 2
print("requires grad inside no_grad:", z.requires_grad)
''', result='''
            16.0 -24.0 16.0 8.0
            accumulated: 6.0
            requires grad inside no_grad: False
            ''', run=True, env='DL'),
        P('''The gradients are -24, 16 and 8, the values derived by hand in lesson 3. Two behaviours matter for training. First,
           gradients accumulate: each backward call adds to .grad rather than replacing it, which is useful for summing gradients
           over several small batches but means the training loop must clear them before each step, with optimizer.zero_grad().
           Second, recording the graph costs memory and time, so evaluation code runs inside torch.no_grad(), where no graph is
           kept.'''),
        H('Modules'),
        P('''Layers are objects of nn.Module subclasses that hold their parameters and define a forward method. nn.Linear(64, 128)
           holds a 64 by 128 weight matrix, stored transposed as 128 by 64, and 128 biases, initialised with a scheme scaled to the
           number of inputs. nn.Sequential chains modules; a custom class gives full control over the forward pass. Calling a
           model on a batch runs its forward method.'''),
        CODE('python', '''
import torch
from torch import nn


class DigitNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.hidden = nn.Linear(64, 128)
        self.output = nn.Linear(128, 10)

    def forward(self, x):
        return self.output(torch.relu(self.hidden(x)))   # logits: no softmax here


model = DigitNet()
print(model)
print("parameters:", sum(p.numel() for p in model.parameters()))
print("output shape:", model(torch.zeros(5, 64)).shape)
''', result='''
            DigitNet(
              (hidden): Linear(in_features=64, out_features=128, bias=True)
              (output): Linear(in_features=128, out_features=10, bias=True)
            )
            parameters: 9610
            output shape: torch.Size([5, 10])
            ''', run=True, env='DL'),
        P('''The model has 64 x 128 + 128 + 128 x 10 + 10 = 9,610 parameters, and maps a batch of 5 images to 5 rows of 10 logits.
           The forward method returns logits, not probabilities, because nn.CrossEntropyLoss applies the log-softmax itself in a
           numerically stable way, as lesson 2 recommended.'''),
        H('Data, standardisation and loaders'),
        P('''The dataset is scikit-learn's handwritten digits: 1,797 images of 8 by 8 pixels, each pixel an intensity from 0 to 16,
           with labels 0 to 9. It ships with scikit-learn, so nothing is downloaded. The code splits it into 1,200 training and 597
           validation images and standardises each pixel with statistics from the training images only. Some edge pixels are zero
           in every training image; their standard deviation is zero, and dividing by it, or by a tiny number added to it, would
           turn any non-zero value in a validation image into an enormous input. Setting their divisor to one leaves them as they
           are. A DataLoader then serves shuffled mini-batches.'''),
        CODE('python', DIGITS + '''
print("training", tuple(X_train.shape), "validation", tuple(X_val.shape))
print("pixels constant in training:", int((torch.tensor(std) == 1.0).sum()))
loader = DataLoader(TensorDataset(X_train, y_train), batch_size=64, shuffle=True,
                    generator=torch.Generator().manual_seed(0))
xb, yb = next(iter(loader))
print("one batch:", tuple(xb.shape), tuple(yb.shape), "batches per epoch:", len(loader))
''', result='''
            training (1200, 64) validation (597, 64)
            pixels constant in training: 3
            one batch: (64, 64) (64,) batches per epoch: 19
            ''', run=True, chain=True, env='DL'),
        H('The training loop'),
        P('''Every PyTorch training loop has the same skeleton: for each batch, clear the gradients, run the forward pass and compute
           the loss, run the backward pass, and let the optimiser update the weights. Periodically, switch the model to evaluation
           mode and measure the loss and accuracy on the validation set without tracking gradients. The function below writes the
           loop once, with the five steps numbered, and reports every five epochs; the training loss reported is the average over
           the epoch's batches, not the loss of the last batch.'''),
        CODE('python', TRAIN + '''
model = train()
''', result='''
            epoch  5  train loss 0.4225  validation loss 0.3948  accuracy 0.920
            epoch 10  train loss 0.1533  validation loss 0.1817  accuracy 0.958
            epoch 15  train loss 0.0860  validation loss 0.1245  accuracy 0.972
            epoch 20  train loss 0.0546  validation loss 0.0987  accuracy 0.975
            ''', run=True, chain=True, env='DL'),
        P('''After 20 epochs, a network with one hidden layer classifies about 97% of the validation digits correctly. The validation
           loss is still falling, so training longer would likely help a little; lesson 6 shows what happens when it goes on too
           long. Notice the two calls that are easy to forget: model.train() before training, and model.eval() before evaluating.
           This network has no dropout or batch normalisation, so the modes do not change its output yet, but networks that do
           behave differently in the two modes, and forgetting the switch is a classic bug.'''),
        H('Shapes: the most common silent bug'),
        P('''PyTorch broadcasts tensors as NumPy does, which is convenient until shapes disagree by accident. A regression model
           usually outputs a column of shape (N, 1), while its targets are often a flat vector of shape (N,). Subtracting one from
           the other does not fail: broadcasting builds an N by N matrix of every prediction minus every target, and the mean of
           its squares is a meaningless number that training will still dutifully minimise. The example shows the difference
           with three perfect predictions.'''),
        CODE('python', '''
import torch

prediction = torch.tensor([[1.0], [2.0], [3.0]])   # shape (3, 1): what a model with one output returns
target = torch.tensor([1.0, 2.0, 3.0])             # shape (3,)
print("difference shape:", tuple((prediction - target).shape))
print("wrong loss:", round(((prediction - target) ** 2).mean().item(), 4))
print("right loss:", ((prediction.squeeze(1) - target) ** 2).mean().item())
''', result='''
            difference shape: (3, 3)
            wrong loss: 1.3333
            right loss: 0.0
            ''', run=True, env='DL'),
        P('''The predictions are perfect, yet the broadcast version reports a loss of 1.33, because it also compares each prediction
           with the other targets. nn.MSELoss emits a warning when the two shapes differ, which is a reason to read warnings
           rather than silence them. Classification has its own convention: nn.CrossEntropyLoss takes logits of shape (N, C) and
           targets of shape (N,) holding integer class indices of type int64, not one-hot vectors. Printing shapes while writing
           a training loop, and asserting them in code that others will reuse, catches this whole family of bugs.'''),
        H('Custom datasets'),
        P('''TensorDataset suits data that fits in memory as tensors. For images on disk, records in a database or anything
           transformed on the fly, write a Dataset class with two methods: __len__ returns the number of examples and
           __getitem__ returns one example by index, loading and transforming it only when asked. The DataLoader then handles
           batching and shuffling, and with num_workers above zero it loads batches in parallel processes. On Windows and macOS
           those processes are started fresh, so a script that uses workers must keep its training code under an
           if __name__ == "__main__": guard.'''),
        H('Reproducibility'),
        P('''A training run involves randomness in the initial weights, the order of batches, dropout masks and some GPU operations.
           Seeding torch fixes the first and third; giving the DataLoader its own seeded generator fixes the order of batches. With
           both, the same code on the same machine and library versions gives identical results, which the code checks by
           training twice and comparing every parameter. On GPUs, some operations are non-deterministic by default;
           torch.use_deterministic_algorithms(True) forbids them, at some cost in speed.'''),
        CODE('python', '''
first = train(seed=0, report=False)
second = train(seed=0, report=False)
third = train(seed=1, report=False)
same = lambda m1, m2: all(torch.equal(p, q) for p, q in zip(m1.parameters(), m2.parameters()))
print("same seed, identical weights:     ", same(first, second))
print("different seed, identical weights:", same(first, third))
''', result='''
            same seed, identical weights:      True
            different seed, identical weights: False
            ''', run=True, chain=True, env='DL'),
        P('''Reproducibility is not the same as reliability. Two seeds give different networks with slightly different accuracies,
           and a result that holds for one seed only is not a result. Report the mean and spread over several seeds when comparing
           models, as the MLOps course recommends for any experiment.'''),
        H('Saving and loading'),
        P('''A model's learned state is its state_dict, a dictionary from parameter names to tensors. Saving the state_dict, rather
           than the whole model object, keeps the file independent of the code's exact class layout; to load it, build the same
           architecture and load the dictionary into it. Load files only from trusted sources: torch.load reads a pickle-based
           format, and recent versions restrict it to tensors and plain data by default with weights_only=True.'''),
        CODE('python', '''
torch.save(model.state_dict(), "digits.pt")
restored = make_model()
restored.load_state_dict(torch.load("digits.pt", weights_only=True))
restored.eval()
with torch.no_grad():
    print("restored model gives identical outputs:", torch.equal(model(X_val), restored(X_val)))
print(list(model.state_dict().keys()))
''', result='''
            restored model gives identical outputs: True
            ['0.weight', '0.bias', '2.weight', '2.bias']
            ''', run=True, chain=True, env='DL'),
        P('''The keys name each layer by its position in the Sequential container. For training that must resume after an
           interruption, also save the optimiser's state_dict, which holds Adam's running moments, and the epoch number; restarting
           Adam from zero moments after a crash changes the course of training.'''),
        H('Freezing parameters'),
        P('''Sometimes only part of a network should learn. When adapting a network trained on one task to another, the usual first
           step is to keep the early layers fixed and train only a new final layer, which module 3 does with convolutional
           networks. Setting requires_grad to False on a parameter stops autograd from computing its gradient, and passing only the
           trainable parameters to the optimiser makes the intent explicit. Counting trainable and frozen parameters before a run
           is a cheap check that the freeze did what you meant: a model that trains suspiciously fast, or not at all, has often
           frozen the wrong layers.'''),
        H('From the lessons to the library'),
        P('''Every piece of this lesson has a counterpart in module 1. The weights and biases written as NumPy arrays are the
           parameters of nn.Linear; the forward function is the forward method; the hand-derived backward pass is loss.backward();
           the update w = w - eta * gradient is optimizer.step(); and the loop over mini-batches written with index slicing is a
           DataLoader. Nothing about the mathematics has changed. What PyTorch removes is the bookkeeping that grows with every new
           layer type, and with it a whole category of errors in hand-written derivatives. When a PyTorch model misbehaves, the
           debugging questions are still the ones from module 1: are the shapes right, is the loss at chance level at the start,
           do the gradients have sensible sizes, and does the loss fall on a single small batch?'''),
        H('Where the GPU comes in'),
        P('''On a machine with a supported GPU, the same code runs there after two changes: create device = torch.device("cuda") and
           move the model and every batch to it with .to(device). The arithmetic is identical; only its speed changes, often by a
           factor of ten to a hundred for large networks. The networks in this course are small enough that a CPU is sufficient,
           and the free notebook services that offer GPUs are an option when you want to train larger models.'''),
        H('Common mistakes'),
        LIST(
            'Forgetting optimizer.zero_grad(), so gradients from previous batches add up.',
            'Applying softmax before nn.CrossEntropyLoss, which expects logits.',
            'Evaluating without model.eval() or without torch.no_grad().',
            'Standardising with statistics from the whole dataset, or dividing by a zero standard deviation.',
            'Seeding torch but not the DataLoader, so batch order still varies between runs.',
        ),
        EX('ex1', 'Count the parameters',
           'Build a network and count its parameters.',
           '''Build nn.Sequential with layers Linear(64, 32), ReLU, Linear(32, 32), ReLU and Linear(32, 10). Print the number of
              parameters of each Linear layer in order, as a list, then the total.''',
           solution='''
from torch import nn

model = nn.Sequential(nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 32), nn.ReLU(), nn.Linear(32, 10))
per_layer = [sum(p.numel() for p in layer.parameters()) for layer in model if isinstance(layer, nn.Linear)]
print(per_layer)
print(sum(p.numel() for p in model.parameters()))
''',
           expected='''
            [2080, 1056, 330]
            3466
            ''',
           hint='p.numel() gives the number of elements of a parameter tensor.',
           hints=['Iterate over the Sequential and keep the layers that are nn.Linear.',
                  'The total is sum(p.numel() for p in model.parameters()).'],
           checks=['isinstance(layer, nn.Linear)', 'p.numel()'],
           starter='''
from torch import nn
''',
           explanation='''Each Linear layer holds inputs times outputs weights plus one bias per output: 64 x 32 + 32 = 2,080,
              32 x 32 + 32 = 1,056 and 32 x 10 + 10 = 330. ReLU layers have no parameters.''',
           env='DL'),
        EX('ex2', 'One training step',
           'Perform a single optimisation step by hand.',
           '''The starter fits a line to five points with a one-input nn.Linear and mean squared error. Write one training step with
              SGD at learning rate 0.1: zero the gradients, compute the loss, call backward, step. Print the loss before the step
              and the loss after it, each rounded to 4 decimals.''',
           solution='''
import torch
from torch import nn

torch.manual_seed(0)
x = torch.tensor([[0.0], [1.0], [2.0], [3.0], [4.0]])
y = 2 * x + 1
model = nn.Linear(1, 1)
optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
loss_fn = nn.MSELoss()

optimizer.zero_grad()
loss = loss_fn(model(x), y)
loss.backward()
optimizer.step()
print(round(loss.item(), 4))
with torch.no_grad():
    print(round(loss_fn(model(x), y).item(), 4))
''',
           expected='''
            28.1172
            3.2682
            ''',
           hint='The four calls are zero_grad, the loss, backward and step, in that order.',
           hints=['Evaluate the loss after the step inside torch.no_grad().'],
           checks=['optimizer.zero_grad()', 'loss.backward()', 'optimizer.step()'],
           starter='''
import torch
from torch import nn

torch.manual_seed(0)
x = torch.tensor([[0.0], [1.0], [2.0], [3.0], [4.0]])
y = 2 * x + 1
model = nn.Linear(1, 1)
optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
loss_fn = nn.MSELoss()
''',
           explanation='''A single step against the gradient cuts the loss from 28.1 to 3.3; repeating that step over batches and
              epochs is exactly the training loop of this lesson.''',
           env='DL'),
        SUMMARY(
            'Tensors are arrays that track gradients and can move to a GPU; from_numpy shares memory, tensor copies.',
            'backward() applies the chain rule over the recorded graph; gradients accumulate until zero_grad().',
            'nn.Module holds parameters and a forward method; CrossEntropyLoss expects logits.',
            'The loop: zero_grad, forward and loss, backward, step; evaluate in eval mode under no_grad.',
            'Seed torch and the DataLoader for reproducibility; save and load state_dicts, and only trusted files.',
        ),
    ])

OVERFIT = '''
import numpy as np
import torch
from torch import nn
from sklearn.datasets import load_digits

digits = load_digits()
X, y = digits.data.astype(np.float32), digits.target
order = np.random.default_rng(0).permutation(len(X))
small_train, val_idx = order[:200], order[1200:]          # only 200 training images this time
mean, std = X[small_train].mean(axis=0), X[small_train].std(axis=0)
std[std == 0] = 1.0
X_all, y_all = torch.tensor((X - mean) / std), torch.tensor(y)
train_rows = torch.tensor(small_train)


def run(dropout=0.0, weight_decay=0.0, epochs=300):
    torch.manual_seed(0)
    drop = [nn.Dropout(dropout)] if dropout else []
    model = nn.Sequential(nn.Linear(64, 512), nn.ReLU(), *drop, nn.Linear(512, 512), nn.ReLU(), *drop, nn.Linear(512, 10))
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=weight_decay)
    loss_fn, history = nn.CrossEntropyLoss(), []
    generator = torch.Generator().manual_seed(0)
    for epoch in range(epochs):
        model.train()
        perm = torch.randperm(len(train_rows), generator=generator)
        for start in range(0, len(train_rows), 32):
            rows = train_rows[perm[start:start + 32]]
            optimizer.zero_grad()
            loss_fn(model(X_all[rows]), y_all[rows]).backward()
            optimizer.step()
        model.eval()
        with torch.no_grad():
            val_logits = model(X_all[val_idx])
            history.append((loss_fn(model(X_all[train_rows]), y_all[train_rows]).item(),
                            loss_fn(val_logits, y_all[val_idx]).item(),
                            (val_logits.argmax(dim=1) == y_all[val_idx]).float().mean().item()))
    return history
'''

L6 = lesson(
    'dl-l6', 'Making Deep Networks Train and Generalise', 'dl-m2',
    objectives=[
        'Choose an initialisation from the variance argument, and show its effect on deep activations',
        'Explain batch and layer normalisation and their different behaviour in training and evaluation',
        'Diagnose overfitting from training and validation curves, and apply early stopping, weight decay and dropout',
        'Run the sanity checks that catch most training bugs before a long run',
    ],
    prerequisites=['Lessons 1 to 5 of this course', 'Models That Survive Contact: overfitting and validation'],
    references=[
        ('glorot-2010', 'Understanding the difficulty of training deep feedforward neural networks'),
        ('he-2015', 'Delving deep into rectifiers: the initialisation for ReLU'),
        ('batchnorm-paper', 'Batch normalization'),
        ('layernorm-paper', 'Layer normalization'),
        ('dropout-paper', 'Dropout'),
        ('cs231n-nn3', 'Babysitting the learning process'),
    ],
    blocks=[
        P('''A network that can represent a function still has to be trained to it, and a network trained to fit its data still has
           to work on new data. This lesson covers both halves. The first is about getting signals and gradients through many
           layers: initialisation and normalisation. The second is about generalisation: recognising overfitting and the tools that
           limit it. It ends with the checks experienced practitioners run before committing to a long training job.'''),
        H('Initialisation: keeping the signal alive'),
        P('''Each layer multiplies its input by a weight matrix. If the weights are too small, the activations shrink layer after
           layer until they vanish; too large, and they grow until units saturate or overflow. The variance argument gives the
           right scale. For a unit summing n inputs with independent weights of variance Var(w) and inputs of variance Var(x), the
           pre-activation has variance n Var(w) Var(x). Keeping it equal to Var(x) needs Var(w) = 1/n. Xavier Glorot and Yoshua
           Bengio's scheme, for tanh, uses that, averaged over inputs and outputs; Kaiming He and colleagues showed that ReLU, which
           zeroes about half its inputs, needs twice as much.'''),
        F(r'\operatorname{Var}(z) = n_{\text{in}}\,\operatorname{Var}(w)\,\operatorname{Var}(x) \;\Rightarrow\; \operatorname{Var}(w) = \frac{1}{n_{\text{in}}} \text{ (tanh)}, \qquad \operatorname{Var}(w) = \frac{2}{n_{\text{in}}} \text{ (ReLU, He)}',
          (r'n_{\text{in}}', 'the number of inputs to the layer, its fan-in'),
          (r'z', 'a unit\'s pre-activation'),
          (r'\operatorname{Var}(w)', 'the variance of the initial weights')),
        P('''The code sends a batch of 512 random inputs through 20 layers of 256 units, without training, and prints the standard
           deviation of the activations after layers 1, 6, 11, 16 and 20 for four schemes.'''),
        CODE('python', '''
import torch

torch.manual_seed(1)
x = torch.randn(512, 256)                    # a batch of 512 random inputs with 256 features
schemes = [("std 0.01, tanh", lambda n: 0.01, torch.tanh),
           ("1/n, tanh", lambda n: (1 / n) ** 0.5, torch.tanh),
           ("1/n, ReLU", lambda n: (1 / n) ** 0.5, torch.relu),
           ("2/n (He), ReLU", lambda n: (2 / n) ** 0.5, torch.relu)]
for name, scale, activation in schemes:
    torch.manual_seed(0)
    h, stds = x, []
    for layer in range(20):
        h = activation(h @ (torch.randn(256, 256) * scale(256)))
        stds.append(h.std().item())
    print(f"{name:15}", " ".join(f"{s:8.2g}" for s in stds[0::5] + [stds[-1]]))
''', result='''
            std 0.01, tanh      0.16  1.7e-05  1.8e-09  1.8e-13  1.2e-16
            1/n, tanh           0.63      0.3     0.22     0.18     0.16
            1/n, ReLU           0.58    0.087    0.017   0.0028  0.00063
            2/n (He), ReLU      0.83     0.69     0.76     0.71     0.65
            ''', run=True, env='DL'),
        P('''With a fixed small scale, the signal is gone after a few layers; by layer 20 it is around 1e-16, and gradients flowing
           back would vanish just as fast. The 1/n scale keeps tanh activations alive, slowly shrinking. With ReLU, the same scale
           loses half the variance at every layer, while He's 2/n holds the activations steady across all 20. PyTorch's layers use
           a default scaled by fan-in, and torch.nn.init provides xavier_normal_ and kaiming_normal_ to choose a scheme explicitly,
           which is worth doing for deep ReLU stacks.'''),
        H('Normalisation layers'),
        P('''Initialisation sets the scale at the start; training then changes the weights, and the distributions of activations
           drift. Batch normalisation, introduced by Sergey Ioffe and Christian Szegedy in 2015, standardises each feature over the
           current mini-batch, then applies a learned scale and shift so that the layer can still represent any distribution it
           needs. It made much deeper networks trainable and tolerant of larger learning rates.'''),
        F(r'\hat{x} = \frac{x - \mu_{\mathcal{B}}}{\sqrt{\sigma^2_{\mathcal{B}} + \epsilon}}, \qquad y = \gamma\,\hat{x} + \beta',
          (r'\mu_{\mathcal{B}}, \sigma^2_{\mathcal{B}}', 'the mean and variance of the feature over the mini-batch'),
          (r'\gamma, \beta', 'a learned scale and shift for each feature'),
          (r'\epsilon', 'a small constant for numerical safety')),
        CODE('python', '''
import torch

torch.manual_seed(0)
bn = torch.nn.BatchNorm1d(3)
batch = torch.randn(256, 3) * torch.tensor([1.0, 10.0, 100.0]) + torch.tensor([0.0, 5.0, -50.0])
bn.train()
out = bn(batch)
show = lambda t: [round(v, 2) for v in t.tolist()]
print("batch means:                    ", show(batch.mean(dim=0)))
print("training mode, output means ~ 0:", bool(out.mean(dim=0).abs().max() < 1e-5))
print("training mode, output stds:     ", show(out.std(dim=0)))
print("running means after one batch:  ", show(bn.running_mean))
bn.eval()
print("evaluation mode, output means:  ", show(bn(batch).mean(dim=0)))
''', result='''
            batch means:                     [0.01, 5.99, -42.05]
            training mode, output means ~ 0: True
            training mode, output stds:      [1.0, 1.0, 1.0]
            running means after one batch:   [0.0, 0.6, -4.2]
            evaluation mode, output means:   [0.01, 1.65, -1.11]
            ''', run=True, env='DL'),
        P('''In training mode, three features on wildly different scales come out with mean zero and standard deviation one. The layer
           also keeps running averages of the batch statistics, updated with momentum 0.1, so after one batch they have moved only a
           tenth of the way from their initial values towards the batch means. In evaluation mode the layer uses those running
           averages instead of the batch's own statistics, so a prediction does not depend on which other examples share its batch;
           here, with averages that have seen a single batch, the evaluation outputs are far from standardised. This difference
           between modes is why model.eval() matters. Layer normalisation standardises each example across its own features instead
           of across the batch, so it behaves identically in both modes and at any batch size; transformers use it.'''),
        H('Overfitting, measured'),
        P('''With 1,200 training images, lesson 5's network generalised well. With 200 images and a network of over 300,000
           parameters, the network can memorise its training set. The experiment trains such a network for 300 epochs under four
           settings, combining dropout of 0.5 and AdamW weight decay of 0.1, and records the training loss, validation loss and
           validation accuracy after every epoch. It takes about a minute.'''),
        CODE('python', OVERFIT + '''
results = {}
for dropout, weight_decay in [(0.0, 0.0), (0.5, 0.0), (0.0, 0.1), (0.5, 0.1)]:
    history = run(dropout, weight_decay)
    results[(dropout, weight_decay)] = history
    best = int(np.argmin([h[1] for h in history]))
    final = history[-1]
    print(f"dropout {dropout}, decay {weight_decay}: final train loss {final[0]:.4f}, val loss {final[1]:.3f}, "
          f"val accuracy {final[2]:.3f} | best val loss {history[best][1]:.3f} at epoch {best + 1}")
''', result='''
            dropout 0.0, decay 0.0: final train loss 0.0000, val loss 0.292, val accuracy 0.943 | best val loss 0.230 at epoch 10
            dropout 0.5, decay 0.0: final train loss 0.0000, val loss 0.356, val accuracy 0.950 | best val loss 0.229 at epoch 27
            dropout 0.0, decay 0.1: final train loss 0.0000, val loss 0.263, val accuracy 0.943 | best val loss 0.230 at epoch 10
            dropout 0.5, decay 0.1: final train loss 0.0000, val loss 0.282, val accuracy 0.946 | best val loss 0.228 at epoch 27
            ''', run=True, chain=True, env='DL'),
        P('''Every setting drives the training loss to essentially zero: the network memorises all 200 images. Without regularisation,
           the validation loss is lowest after about ten epochs and then rises, while validation accuracy barely changes: the
           network keeps the same answers but grows ever more confident in them, including in its mistakes, and cross-entropy
           punishes confident mistakes. Weight decay limits that rise; dropout raises the final validation loss here while slightly
           improving accuracy; the combination sits between. These effects are modest and mixed, which is typical: regularisers are
           not guaranteed improvements, and their settings must be tuned on validation data like any other hyperparameter. The
           clearest gain in this experiment comes from stopping early, at the epoch of lowest validation loss.'''),
        CODE('python', '''
import matplotlib.pyplot as plt

history = np.array(results[(0.0, 0.0)])
epochs = np.arange(1, len(history) + 1)
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(epochs, history[:, 0], color="#0072B2", label="training loss")
ax.plot(epochs, history[:, 1], color="#D55E00", label="validation loss")
best = int(np.argmin(history[:, 1]))
ax.axvline(best + 1, color="#9CA3AF", linestyle="--", linewidth=1)
ax.annotate("lowest validation loss", xy=(best + 1, history[best, 1]), xytext=(40, 0.75),
            arrowprops=dict(arrowstyle="->", color="#4B5563"), color="#374151")
ax.set(xscale="log", xlabel="epoch (log scale)", ylabel="cross-entropy", ylim=(0, 1.6),
       title="200 training images: memorised, then overconfident")
ax.legend(loc="upper right")
''', result='', run=True, chain=True, figure='dl-overfit-curves', env='DL'),
        FIG('dl-overfit-curves', 'A line chart with epochs on a logarithmic horizontal axis from 1 to 300 and cross-entropy from 0 to 1.6. The blue training loss falls from about 1.4 after the first epoch to nearly zero by epoch 10 and stays there. The vermilion validation loss falls quickly to a minimum of about 0.23 near epoch 10, marked by a dashed vertical line and an arrow labelled lowest validation loss, then rises slowly to about 0.29 by epoch 300.',
            '''Training loss keeps falling as the network memorises its 200 images; validation loss bottoms out early and then climbs as the network grows overconfident.'''),
        H('The tools against overfitting'),
        TABLE(['Tool', 'What it does', 'Notes'], [
            ['more data', 'gives the network less to memorise per example', 'the most reliable remedy when available'],
            ['data augmentation', 'creates new examples by transforming existing ones', 'shifts, flips, crops for images; noise for signals'],
            ['early stopping', 'keeps the weights from the epoch of best validation loss', 'cheap; needs a validation set'],
            ['weight decay', 'shrinks weights towards zero at every step', 'use AdamW with Adam-style optimisers'],
            ['dropout', 'randomly zeroes units during training', 'forces redundancy; off in evaluation mode'],
            ['smaller network', 'reduces capacity directly', 'often worse than a large regularised one'],
        ]),
        P('''Dropout, introduced by Nitish Srivastava and colleagues in 2014, sets each unit's output to zero with probability p during
           training, so the network cannot rely on any single unit. To keep the expected value of each output unchanged, the
           surviving outputs are multiplied by 1/(1 - p); at evaluation time, dropout does nothing. The code shows both modes.'''),
        CODE('python', '''
import torch

torch.manual_seed(0)
dropout = torch.nn.Dropout(p=0.5)
ones = torch.ones(8)
dropout.train()
print("training:  ", dropout(ones).tolist())
dropout.eval()
print("evaluation:", dropout(ones).tolist())
''', result='''
            training:   [0.0, 0.0, 2.0, 0.0, 0.0, 0.0, 2.0, 2.0]
            evaluation: [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
            ''', run=True, env='DL'),
        P('''In training mode, roughly half the values are zeroed and the survivors are doubled, so the average stays near one; in
           evaluation mode the input passes through unchanged. A network evaluated in training mode by mistake gives noisy,
           degraded predictions that change from call to call.'''),
        H('Overconfidence and label smoothing'),
        P('''The experiment showed a network whose answers stayed the same while its confidence grew without limit. Cross-entropy
           rewards that: the loss of a correct prediction only reaches zero when its probability reaches one, which needs logits
           of unbounded size. Label smoothing changes the target instead of the network. With smoothing epsilon, the true class
           gets a target probability of 1 - epsilon plus its share of epsilon spread evenly over all K classes, so the best
           achievable prediction is confident but not certain. In PyTorch it is one argument,
           nn.CrossEntropyLoss(label_smoothing=0.1). It is standard in image classification and machine translation, and it
           often improves calibration, the agreement between predicted probabilities and observed frequencies discussed in
           lesson 2, as well as accuracy.'''),
        F(r'q_k = (1 - \epsilon)\,\mathbf{1}[k = y] + \frac{\epsilon}{K}',
          (r'q_k', 'the target probability for class k'),
          (r'y', 'the true class'),
          (r'\epsilon', 'the smoothing amount, often 0.1'),
          (r'K', 'the number of classes')),
        H('Data augmentation'),
        P('''The most effective regulariser is more data, and augmentation manufactures it from the data you have by applying
           transformations that should not change the label: shifting, cropping, flipping or slightly rotating an image, adding
           noise to a signal, masking a span of an audio spectrogram. The transformation must respect the task. A horizontal flip
           is harmless for photographs of goats or millet fields, but turns some handwritten digits into other symbols, and a
           rotation of 180 degrees turns a 6 into a 9. Augmentation is applied only to training batches, freshly at random for
           each epoch, never to validation or test data. Module 3 measures its effect on a convolutional network.'''),
        H('Residual connections'),
        P('''Initialisation and normalisation help signals cross dozens of layers. Residual connections, which module 3 meets in
           ResNet, let them cross hundreds: each block computes x + F(x) instead of F(x), so the identity path carries the signal and
           the gradient straight through, and each block only has to learn a correction. Transformers use the same device around
           every attention and feed-forward layer.'''),
        H('Sanity checks before a long run'),
        P('''Most training failures are bugs, not subtle optimisation problems, and a few cheap checks catch them. First, the loss
           of an untrained classifier with K classes should be close to ln K, the cross-entropy of a uniform guess: for 10 digits,
           about 2.30. A much larger value points at initialisation or input scaling. Second, the network should be able to
           memorise a single small batch to nearly zero loss; if it cannot, the model, the loss or the update is broken. Third,
           watch the loss in the first hundred steps for a learning rate that is far too high or too low.'''),
        CODE('python', '''
torch.manual_seed(0)
net = nn.Sequential(nn.Linear(64, 128), nn.ReLU(), nn.Linear(128, 10))
loss_fn = nn.CrossEntropyLoss()
xb, yb = X_all[train_rows[:16]], y_all[train_rows[:16]]
with torch.no_grad():
    print(f"untrained loss {loss_fn(net(xb), yb).item():.2f}, ln 10 = {np.log(10):.2f}")
optimizer = torch.optim.Adam(net.parameters(), lr=1e-2)
for step in range(100):
    optimizer.zero_grad()
    loss = loss_fn(net(xb), yb)
    loss.backward()
    optimizer.step()
print(f"after 100 steps on one batch of 16: loss {loss.item():.4f}")
''', result='''
            untrained loss 2.34, ln 10 = 2.30
            after 100 steps on one batch of 16: loss 0.0000
            ''', run=True, chain=True, env='DL'),
        P('''The untrained loss is close to ln 10, and the network memorises a batch of 16 images almost perfectly within 100 steps:
           the model, loss and optimiser are wired correctly, and any later failure to learn is about data, capacity or
           hyperparameters rather than a bug.'''),
        H('Monitoring a run'),
        P('''During a long run, log more than the loss. The global norm of the gradient, the same quantity gradient clipping
           measures, shows whether training is stable: a sudden spike often precedes a loss explosion, and a norm that falls to
           nearly zero early suggests dead units or saturation. The ratio of each update to the size of the weights it changes
           is another useful gauge; around one in a thousand per step is a common sign of a healthy learning rate. Log the
           learning rate itself when a schedule is in use, and log validation metrics at regular intervals rather than only at
           the end, so that early stopping has something to work with and a failed run can be stopped early instead of finished.
           The experiment-tracking tools of the MLOps course record all of these alongside the code version and data version that
           produced them.'''),
        H('Common mistakes'),
        LIST(
            'Initialising deep ReLU networks with a scheme meant for tanh, or with a fixed small scale.',
            'Evaluating models with batch normalisation or dropout in training mode.',
            'Watching only accuracy, and missing a rising validation loss that signals overconfidence.',
            'Adding every regulariser at once without measuring each one on validation data.',
            'Starting a long run without checking the initial loss and the ability to overfit one batch.',
        ),
        EX('ex1', 'He initialisation',
           'Compute and check the He standard deviation.',
           '''For a ReLU layer with 256 inputs and 128 outputs, compute the He standard deviation sqrt(2 / fan_in) and print it
              rounded to 4 decimals. Then, after torch.manual_seed(0), create the weights with torch.nn.init.kaiming_normal_ on an
              empty tensor of shape (128, 256), which PyTorch treats as 128 outputs by 256 inputs, and print their sample standard
              deviation rounded to 3 decimals.''',
           solution='''
import math
import torch

print(round(math.sqrt(2 / 256), 4))
torch.manual_seed(0)
weights = torch.nn.init.kaiming_normal_(torch.empty(128, 256), nonlinearity="relu")
print(round(weights.std().item(), 3))
''',
           expected='''
            0.0884
            0.088
            ''',
           hint="PyTorch stores a Linear layer's weight as (outputs, inputs), and kaiming_normal_ uses the inputs as fan-in.",
           hints=['math.sqrt(2 / 256) gives the target.', 'Pass nonlinearity="relu" to kaiming_normal_.'],
           checks=['math.sqrt(2 / 256)', 'kaiming_normal_'],
           starter='''
import math
import torch
''',
           explanation='''The target is sqrt(2/256) = 0.0884, and the 32,768 sampled weights have a standard deviation of 0.088,
              equal to it within sampling noise: the library implements exactly the variance argument of this lesson.''',
           env='DL'),
        EX('ex2', 'Inverted dropout by hand',
           'Implement dropout and check that it preserves the mean.',
           '''Without PyTorch, apply inverted dropout with p = 0.5 to an array of 100,000 ones: draw a mask that keeps each value with
              probability 0.5 using np.random.default_rng(0).random, zero the dropped values and divide the kept ones by 0.5. Print
              the fraction of values kept rounded to 3 decimals and the mean of the output rounded to 3.''',
           solution='''
import numpy as np

rng = np.random.default_rng(0)
p = 0.5
x = np.ones(100_000)
keep = rng.random(x.shape) >= p
out = np.where(keep, x / (1 - p), 0.0)
print(round(keep.mean(), 3))
print(round(out.mean(), 3))
''',
           expected='''
            0.499
            0.998
            ''',
           hint='Keep a value when the uniform draw is at least p, and scale kept values by 1 / (1 - p).',
           hints=['np.where(keep, x / (1 - p), 0.0) applies mask and scaling together.'],
           checks=['x / (1 - p)', 'rng.random(x.shape) >= p'],
           starter='''
import numpy as np

rng = np.random.default_rng(0)
p = 0.5
x = np.ones(100_000)
''',
           explanation='''Close to half the values survive (0.499) and are doubled, so the mean stays close to one (0.998): the next
              layer sees inputs of the same expected size in training and in evaluation, when dropout is off.'''),
        SUMMARY(
            'Initialise with Var(w) = 1/fan-in for tanh and 2/fan-in for ReLU, so activations neither vanish nor explode.',
            'Batch norm standardises over the batch with running averages for evaluation; layer norm works per example.',
            'Overfitting shows as falling training loss and rising validation loss; accuracy may hide it.',
            'Early stopping, weight decay, dropout and augmentation help, by amounts that must be measured.',
            'Check the initial loss against ln K and the ability to overfit one batch before long runs.',
        ),
    ])
