"""Deep Learning, lessons 8 and 9 (module 3): convolutional networks in PyTorch, modern architectures
and transfer learning. Examples run in the DL environment (PyTorch on CPU). Imported by dl_m3."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, F, FIG, EX, lesson

IMAGES = '''
import numpy as np
import torch
from torch import nn
from sklearn.datasets import load_digits

digits = load_digits()
images = torch.tensor(digits.images, dtype=torch.float32).unsqueeze(1) / 16.0   # (1797, 1, 8, 8), values 0 to 1
labels = torch.tensor(digits.target)
order = torch.tensor(np.random.default_rng(0).permutation(len(images)))
train_idx, val_idx = order[:1200], order[1200:]


def shift(batch, dx):
    """Move images dx pixels to the right (left if negative), filling the gap with background zeros."""
    if dx == 0:
        return batch.clone()
    out = torch.zeros_like(batch)
    if dx > 0:
        out[..., dx:] = batch[..., :-dx]
    else:
        out[..., :dx] = batch[..., -dx:]
    return out
'''

TRAIN = '''
def train(make, augment=False, epochs=30, seed=0):
    torch.manual_seed(seed)
    model = make()
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.CrossEntropyLoss()
    generator = torch.Generator().manual_seed(seed)
    for epoch in range(epochs):
        model.train()
        perm = train_idx[torch.randperm(len(train_idx), generator=generator)]
        for start in range(0, len(perm), 64):
            rows = perm[start:start + 64]
            xb = images[rows]
            if augment:                          # shift each batch by -1, 0 or +1 pixel, chosen at random
                xb = shift(xb, int(torch.randint(-1, 2, (1,), generator=generator)))
            optimizer.zero_grad()
            loss_fn(model(xb), labels[rows]).backward()
            optimizer.step()
    return model.eval()


def accuracy(model, batch):
    with torch.no_grad():
        return (model(batch).argmax(dim=1) == labels[val_idx]).float().mean().item()
'''

L8 = lesson(
    'dl-l8', 'Training a Convolutional Network', 'dl-m3',
    objectives=[
        'Use PyTorch\'s convolution and pooling layers with the N, C, H, W layout, and check them against a NumPy version',
        'Build a small convolutional network, trace its shapes and count its parameters',
        'Compare convolutional and dense networks fairly, including their robustness to shifted inputs',
        'Apply data augmentation and analyse the errors that remain',
    ],
    prerequisites=['Lessons 5 and 7 of this course'],
    references=[
        ('torch-conv2d', 'Conv2d: parameters, shapes and output size'),
        ('cs231n-cnn', 'ConvNet architectures: layer patterns'),
        ('lecun-cnn', 'Convolutional networks for isolated character recognition'),
        ('d2l', 'Convolutional neural networks (LeNet); image augmentation'),
        ('torch-buildmodel', 'Build the neural network'),
    ],
    blocks=[
        P('''Lesson 7 built convolutions by hand. This lesson hands them to PyTorch, trains a small convolutional network on the
           handwritten digits, and asks a sharper question than accuracy alone: what does the convolutional structure buy compared
           with the dense network of lesson 5? The answer is measured on digits shifted sideways by a pixel or two, a change any
           person would ignore. Every run is seeded, so the numbers below are the numbers you will get.'''),
        H('PyTorch\'s convolution, checked'),
        P('''PyTorch stores a batch of images as a four-dimensional tensor of shape (N, C, H, W): batch size, channels, height and
           width. A convolutional layer's weights have shape (C_out, C_in, k, k). Before trusting a library function, it is worth
           checking it against a version you understand. The code repeats lesson 7's loop-based convolution and compares it with
           torch.nn.functional.conv2d on a digit and a random kernel.'''),
        CODE('python', '''
import numpy as np
import torch
import torch.nn.functional as F
from sklearn.datasets import load_digits


def conv2d(image, kernel, padding=0):
    image = np.pad(image, padding)
    k = kernel.shape[0]
    size = image.shape[0] - k + 1
    return np.array([[np.sum(image[i:i + k, j:j + k] * kernel) for j in range(size)] for i in range(size)])


image = load_digits().images[0].astype(np.float32)
kernel = np.random.default_rng(0).normal(size=(3, 3)).astype(np.float32)
ours = conv2d(image, kernel, padding=1)
theirs = F.conv2d(torch.tensor(image).reshape(1, 1, 8, 8), torch.tensor(kernel).reshape(1, 1, 3, 3), padding=1)
print(tuple(theirs.shape), np.allclose(ours, theirs[0, 0].numpy(), atol=1e-4))
''', result='''
            (1, 1, 8, 8) True
            ''', run=True, env='DL'),
        P('''The library returns a tensor of shape (1, 1, 8, 8), one image with one channel, and its values agree with the NumPy loop
           to within floating-point rounding. From here on, nn.Conv2d does the work, thousands of times faster.'''),
        H('The data, scaled globally'),
        P('''The images are scaled by dividing by 16, the maximum intensity, so that every pixel lies between 0 and 1. Lesson 5
           standardised each pixel with its own mean and standard deviation instead. That works for a dense network, which treats
           each pixel as a separate feature anyway, but it ties the input's meaning to positions: a value of 1.5 means something
           different in a corner pixel than in a central one. A convolutional network applies the same kernel everywhere, so it
           should receive inputs on the same scale everywhere. Both networks below receive the same globally scaled inputs, which
           keeps the comparison fair. The shift function moves a batch of images sideways and fills the gap with background.'''),
        H('A small convolutional network'),
        P('''The network follows the classic pattern: convolution, non-linearity, pooling, repeated, then a dense layer that maps the
           final feature maps to the ten classes. The first block turns each 8 by 8 image into 16 feature maps of 4 by 4, the
           second into 32 maps of 2 by 2, and Flatten lays the 128 values out as a vector for the classifier. Tracing the shapes
           layer by layer, as the code does, is the most reliable way to get the size of the first dense layer right.'''),
        CODE('python', IMAGES + '''

def make_cnn():
    return nn.Sequential(
        nn.Conv2d(1, 16, kernel_size=3, padding=1), nn.ReLU(), nn.MaxPool2d(2),     # 16 maps of 4 x 4
        nn.Conv2d(16, 32, kernel_size=3, padding=1), nn.ReLU(), nn.MaxPool2d(2),    # 32 maps of 2 x 2
        nn.Flatten(), nn.Linear(32 * 2 * 2, 10))


def make_mlp():
    return nn.Sequential(nn.Flatten(), nn.Linear(64, 128), nn.ReLU(), nn.Linear(128, 10))


x = images[:5]
for layer in make_cnn():
    x = layer(x)
    print(f"{layer.__class__.__name__:10} {tuple(x.shape)}")
for name, make in [("CNN", make_cnn), ("MLP", make_mlp)]:
    print(name, "parameters:", sum(p.numel() for p in make().parameters()))
''', result='''
            Conv2d     (5, 16, 8, 8)
            ReLU       (5, 16, 8, 8)
            MaxPool2d  (5, 16, 4, 4)
            Conv2d     (5, 32, 4, 4)
            ReLU       (5, 32, 4, 4)
            MaxPool2d  (5, 32, 2, 2)
            Flatten    (5, 128)
            Linear     (5, 10)
            CNN parameters: 6090
            MLP parameters: 9610
            ''', run=True, chain=True, env='DL'),
        P('''The convolutional network has 6,090 parameters: 160 in the first convolution, 4,640 in the second and 1,290 in the
           classifier. The dense network of lesson 5 has 9,610. Fewer parameters is not automatically better, but it means the
           convolutional network is not winning, if it wins, by brute capacity.'''),
        H('Training both networks'),
        P('''The training function is lesson 5's loop with two additions used later: an option to augment each batch with a random
           shift, and a seed that controls initialisation, batch order and the random shifts together. Both networks train for 30
           epochs with Adam at a learning rate of 0.001 on the same 1,200 images and are evaluated on the same 597.'''),
        CODE('python', TRAIN + '''
models = {"MLP": train(make_mlp), "CNN": train(make_cnn)}
for name, model in models.items():
    print(f"{name}: validation accuracy {accuracy(model, images[val_idx]):.3f}")
''', result='''
            MLP: validation accuracy 0.965
            CNN: validation accuracy 0.968
            ''', run=True, chain=True, env='DL'),
        P('''On the original, centred images the two networks are practically tied: 96.5% for the dense network and 96.8% for the
           convolutional one, a difference of two images out of 597. If accuracy on centred digits were all that mattered, the
           convolutional structure would hardly seem worth the trouble.'''),
        H('Shifted digits'),
        P('''Now the decisive test. Each validation image is shifted one or two pixels to the left or right, a change that leaves the
           digit perfectly readable, and both networks are evaluated again. A third model is added: the convolutional network
           trained on randomly shifted batches, which is data augmentation as lesson 6 described it.'''),
        CODE('python', '''
models["CNN, augmented"] = train(make_cnn, augment=True)
shifts = [-2, -1, 0, 1, 2]
curves = {name: [accuracy(model, shift(images[val_idx], dx)) for dx in shifts] for name, model in models.items()}
print("shift (pixels)  ", "  ".join(f"{dx:+d}   " for dx in shifts))
for name, values in curves.items():
    print(f"{name:16}", "  ".join(f"{v:.3f}" for v in values))
''', result='''
            shift (pixels)   -2     -1     +0     +1     +2   
            MLP              0.179  0.429  0.965  0.486  0.116
            CNN              0.305  0.735  0.968  0.605  0.266
            CNN, augmented   0.593  0.963  0.970  0.963  0.715
            ''', run=True, chain=True, env='DL'),
        P('''Shifting the digits by a single pixel cuts the dense network's accuracy to 43% and 49%, and two pixels to 18% and 12%,
           barely above the 10% of guessing. The convolutional network degrades much less, to 74% and 61% at one pixel, but it is
           far from immune: at two pixels it falls to 31% and 27%. The augmented network keeps 96% at a shift of one pixel in
           either direction, the range it saw during training, and holds 59% and 72% at two pixels, a shift it never saw.'''),
        CODE('python', '''
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(7, 4))
styles = {"MLP": ("#0072B2", "o"), "CNN": ("#D55E00", "s"), "CNN, augmented": ("#009E73", "^")}
for name, values in curves.items():
    color, marker = styles[name]
    ax.plot(shifts, values, color=color, marker=marker, markersize=8, linewidth=2, label=name)
ax.set(xlabel="horizontal shift of the validation images (pixels)", ylabel="validation accuracy",
       xticks=shifts, ylim=(0, 1.02), title="Accuracy when the digits move sideways")
ax.legend(loc="lower center")
''', result='', run=True, chain=True, leaf=True, figure='dl-cnn-shift', env='DL'),
        FIG('dl-cnn-shift', 'A line chart of validation accuracy against horizontal shift from minus 2 to plus 2 pixels for three models. All three reach about 0.97 at zero shift. The blue MLP line falls steeply on both sides, to about 0.43 and 0.49 at one pixel and 0.18 and 0.12 at two. The vermilion CNN line falls less, to about 0.74 and 0.61 at one pixel and 0.31 and 0.27 at two. The green augmented CNN line stays near 0.96 at one pixel either side and falls to about 0.59 and 0.72 at two.',
            '''All three models are equally accurate on centred digits; shifted digits separate them. Convolution and pooling help, and training with one-pixel shifts helps most.'''),
        H('Robustness and its limits'),
        P('''Why does the convolutional network not shrug off shifts entirely, as the equivariance of lesson 7 might suggest?
           Equivariance holds for the convolutions, but the network ends in a dense layer that reads the final 2 by 2 feature maps
           position by position, and the two pooling layers together step four pixels at a time, so a one-pixel shift of the input
           moves features across the boundaries of the pooling windows and changes what that dense layer sees. Pooling gives
           tolerance to shifts smaller than its window, not invariance. On 8 by 8 images, where one pixel is an eighth of the
           width, a shift is a large change; on a photograph hundreds of pixels wide, the same architecture tolerates
           proportionally much larger movements. The dense network has no such structure at all: it learned which pixels matter
           for each digit, and a shift moves the digit onto different pixels. Augmentation attacks the problem from the data side,
           showing the network the variation it must learn to ignore, which is why practitioners combine both.'''),
        H('Is the difference real?'),
        P('''A single run on a single seed can mislead, as lesson 5 warned. The code trains each kind of network with three seeds and
           reports the mean and spread of the accuracy on unshifted and on one-pixel-shifted images. Differences much smaller than
           the spread between seeds should not be trusted.'''),
        CODE('python', '''
for name, make, augment in [("MLP", make_mlp, False), ("CNN", make_cnn, False), ("CNN, augmented", make_cnn, True)]:
    plain, moved = [], []
    for seed in (1, 2, 3):
        model = train(make, augment=augment, seed=seed)
        plain.append(accuracy(model, images[val_idx]))
        moved.append(accuracy(model, shift(images[val_idx], 1)))
    print(f"{name:16} unshifted {np.mean(plain):.3f} +/- {np.std(plain):.3f}   shifted +1: {np.mean(moved):.3f} +/- {np.std(moved):.3f}")
''', leaf=True, result='''
            MLP              unshifted 0.968 +/- 0.001   shifted +1: 0.460 +/- 0.010
            CNN              unshifted 0.976 +/- 0.006   shifted +1: 0.638 +/- 0.058
            CNN, augmented   unshifted 0.965 +/- 0.006   shifted +1: 0.953 +/- 0.004
            ''', run=True, chain=True, env='DL'),
        P('''Over three new seeds the picture holds. On centred digits the three models are within about one percentage point of
           each other, 96.5% to 97.6%, differences comparable to the spread between seeds. On images shifted by one pixel the
           differences are far larger than the spread: 46% for the dense network; 64% for the convolutional one, whose spread of
           almost six points shows how much its robustness depends on the particular run; and 95% for the augmented one, which is
           both robust and consistent. The single-seed results above were representative, but only the repeated runs show it.'''),
        H('What the network still gets wrong'),
        P('''Accuracy summarises; errors explain. The code lists the validation images the augmented network misclassifies, grouped by
           true and predicted digit. Looking at the most common confusions, and at the images themselves, says more about what to
           do next than another decimal place of accuracy.'''),
        CODE('python', '''
with torch.no_grad():
    predicted = models["CNN, augmented"](images[val_idx]).argmax(dim=1)
truth = labels[val_idx]
wrong = truth != predicted
counts = {}
for t, p in zip(truth[wrong].tolist(), predicted[wrong].tolist()):
    counts[(t, p)] = counts.get((t, p), 0) + 1
print("errors:", int(wrong.sum()), "of", len(truth))
print("most common (true, predicted) pairs:", sorted(counts.items(), key=lambda item: -item[1])[:4])
''', result='''
            errors: 18 of 597
            most common (true, predicted) pairs: [((7, 9), 2), ((5, 9), 2), ((4, 9), 1), ((5, 4), 1)]
            ''', run=True, chain=True, env='DL'),
        P('''The augmented network misclassifies 18 of the 597 validation images, 3%. No single confusion dominates: the most common,
           a 7 or a 5 read as a 9, occur only twice each, though five of the six errors listed are predictions of 9, a hint that
           the network's idea of a 9 is too broad. With so few errors, the next step is to look at the images themselves: some
           handwritten digits are ambiguous even to people, and no model should be expected to read them. A real project would
           also check whether errors fall disproportionately on some writers or some kinds of form, a question of fairness as much
           as of accuracy.'''),
        H('Designing a small convolutional network'),
        P('''The network in this lesson follows conventions that carry over to larger problems. Kernels are 3 by 3, the smallest size
           with a centre, stacked rather than enlarged when a wider view is needed. Each time pooling or a stride halves the
           resolution, the number of channels doubles, so that the amount of computation per layer stays roughly constant while the
           features become fewer in position and richer in kind. Batch normalisation follows each convolution in deeper networks.
           The classifier at the end is kept small, today usually global average pooling followed by one dense layer, as lesson 9
           explains. Augmentations are chosen for the domain: small shifts and crops for almost any images, flips only where they
           preserve meaning, colour changes for photographs taken under different light. And the first experiment on a new problem
           should be a small network trained quickly, compared with a simple baseline, before anything larger is tried.'''),
        H('From 8 by 8 to real images'),
        P('''Everything in this lesson carries over to photographs, with three practical changes. Images are larger, typically
           resized to around 224 by 224 pixels with three colour channels, so a network needs more layers before its receptive
           fields cover the image, and training needs a GPU to finish in reasonable time. The data no longer fits in memory as one
           tensor, so a Dataset class loads and transforms images from disk on demand, as lesson 5 described. And augmentation
           becomes richer: random crops, flips, small rotations and colour changes, applied freshly to every image in every epoch
           with the transforms of torchvision. The ideas, the shapes and the training loop are the ones you have just used.'''),
        H('Batch normalisation in convolutional networks'),
        P('''Deeper convolutional networks almost always include batch normalisation after each convolution. nn.BatchNorm2d
           normalises each channel over the batch and over all spatial positions together, so a layer with 32 channels learns 32
           scales and 32 shifts, consistent with the idea that a channel is one feature detected everywhere. The convolution before
           it is then usually created with bias=False, since the normalisation's learned shift makes a bias redundant. As in
           lesson 6, the layer behaves differently in training and evaluation, so model.eval() matters.'''),
        H('Common mistakes'),
        LIST(
            'Passing images as (N, H, W) or (N, H, W, C); PyTorch\'s convolutions expect (N, C, H, W).',
            'Computing the input size of the first dense layer by hand and getting it wrong; trace the shapes instead.',
            'Standardising each pixel separately for a convolutional network, which breaks the assumption that a pattern means the same thing everywhere.',
            'Augmenting validation or test images, which makes the evaluation measure something other than the real task.',
            'Judging a model by accuracy alone without looking at which examples it gets wrong.',
        ),
        EX('ex1', 'Trace the shapes',
           'Follow a batch through a convolutional network.',
           '''Build nn.Sequential with Conv2d(3, 8, kernel_size=5), ReLU, MaxPool2d(2), Conv2d(8, 16, kernel_size=3, padding=1),
              MaxPool2d(2) and Flatten. Pass torch.zeros(1, 3, 32, 32) through it one layer at a time and print each layer's class
              name followed by the output shape as a tuple.''',
           solution='''
import torch
from torch import nn

net = nn.Sequential(nn.Conv2d(3, 8, kernel_size=5), nn.ReLU(), nn.MaxPool2d(2),
                    nn.Conv2d(8, 16, kernel_size=3, padding=1), nn.MaxPool2d(2), nn.Flatten())
x = torch.zeros(1, 3, 32, 32)
for layer in net:
    x = layer(x)
    print(layer.__class__.__name__, tuple(x.shape))
''',
           expected='''
            Conv2d (1, 8, 28, 28)
            ReLU (1, 8, 28, 28)
            MaxPool2d (1, 8, 14, 14)
            Conv2d (1, 16, 14, 14)
            MaxPool2d (1, 16, 7, 7)
            Flatten (1, 784)
            ''',
           hint='Iterating over an nn.Sequential yields its layers in order.',
           hints=['Reassign x = layer(x) inside the loop, then print the shape.',
                  'The 5 by 5 convolution without padding turns 32 into 28.'],
           checks=['for layer in net:', 'x = layer(x)'],
           starter='''
import torch
from torch import nn
''',
           explanation='''32 becomes 28 after the unpadded 5 by 5 convolution, 14 after pooling, stays 14 through the padded 3 by 3
              convolution, and becomes 7 after the second pooling, so Flatten produces 16 x 7 x 7 = 784 values per image.''',
           env='DL'),
        EX('ex2', 'Shift augmentation in NumPy',
           'Write the shift used for augmentation and check it.',
           '''Write shift_right(image, dx) for a single 8 by 8 NumPy image: move it dx pixels to the right and fill the first dx columns
              with zeros. Apply it with dx = 2 to the first scikit-learn digit and print two checks: whether the first two columns of
              the result are all zero, and whether the remaining columns equal the original image without its last two columns.''',
           solution='''
import numpy as np
from sklearn.datasets import load_digits


def shift_right(image, dx):
    out = np.zeros_like(image)
    out[:, dx:] = image[:, :-dx]
    return out


image = load_digits().images[0]
moved = shift_right(image, 2)
print(bool(np.all(moved[:, :2] == 0)))
print(bool(np.array_equal(moved[:, 2:], image[:, :-2])))
''',
           expected='''
            True
            True
            ''',
           hint='Start from np.zeros_like(image) and copy the shifted columns in.',
           hints=['out[:, dx:] = image[:, :-dx] moves every column dx places to the right.'],
           checks=['out[:, dx:] = image[:, :-dx]', 'np.zeros_like(image)'],
           starter='''
import numpy as np
from sklearn.datasets import load_digits
''',
           explanation='''The shifted image keeps every column except the last two, which fall off the edge, and gains two blank columns
              on the left. Augmentation applies such shifts at random to training batches so that the network sees digits in many
              positions.'''),
        SUMMARY(
            'PyTorch images are (N, C, H, W); Conv2d weights are (C_out, C_in, k, k).',
            'Trace shapes layer by layer to size the classifier; count parameters to compare models fairly.',
            'Scale image inputs globally for convolutional networks, so a pattern means the same everywhere.',
            'Convolution and pooling make networks more robust to small shifts; augmentation makes them more robust still.',
            'Check differences over several seeds, and read the errors, not only the accuracy.',
        ),
    ])

DEEP = '''
import numpy as np
import torch
from torch import nn
from sklearn.datasets import load_digits

digits = load_digits()
images = torch.tensor(digits.images, dtype=torch.float32).unsqueeze(1) / 16.0
labels = torch.tensor(digits.target)
order = torch.tensor(np.random.default_rng(0).permutation(len(images)))
train_idx, val_idx = order[:1200], order[1200:]
loss_fn = nn.CrossEntropyLoss()


def fit(model, params, rows, targets, epochs, lr=1e-3, seed=0, batch=64):
    """Train model on images[rows] with the given targets, updating only params."""
    optimizer = torch.optim.Adam(params, lr=lr)
    generator = torch.Generator().manual_seed(seed)
    for epoch in range(epochs):
        model.train()
        perm = torch.randperm(len(rows), generator=generator)
        for start in range(0, len(rows), batch):
            idx = perm[start:start + batch]
            optimizer.zero_grad()
            loss_fn(model(images[rows[idx]]), targets[idx]).backward()
            optimizer.step()
    return model.eval()


class Block(nn.Module):
    """A dense layer with ReLU, optionally wrapped in a residual connection."""
    def __init__(self, width, residual):
        super().__init__()
        self.linear = nn.Linear(width, width)
        self.residual = residual

    def forward(self, x):
        out = torch.relu(self.linear(x))
        return x + out if self.residual else out


def deep_net(residual, depth=30, width=64):
    return nn.Sequential(nn.Flatten(), nn.Linear(64, width), nn.ReLU(),
                         *[Block(width, residual) for _ in range(depth)], nn.Linear(width, 10))
'''

L9 = lesson(
    'dl-l9', 'Modern Architectures and Transfer Learning', 'dl-m3',
    objectives=[
        'Trace the main ideas in convolutional architectures from LeNet to ResNet, and what each contributed',
        'Explain and demonstrate why residual connections make very deep networks trainable',
        'Build a residual block with batch normalisation and a projection shortcut',
        'Apply transfer learning by feature extraction and fine-tuning, and judge when it helps',
    ],
    prerequisites=['Lessons 6 to 8 of this course'],
    references=[
        ('resnet-paper', 'Deep residual learning for image recognition'),
        ('cs231n-cnn', 'ConvNet architectures: case studies'),
        ('cs231n-transfer', 'Transfer learning'),
        ('torchvision-models', 'Models and pre-trained weights'),
        ('batchnorm-paper', 'Batch normalization'),
        ('d2l', 'Modern convolutional neural networks'),
    ],
    blocks=[
        P('''The network of lesson 8 had two convolutional layers. The networks that recognise objects in photographs, read medical
           scans or map buildings from satellite images have dozens to hundreds, and almost nobody trains them from scratch. This
           lesson covers the two ideas that make that practical: architectures that stay trainable at great depth, above all the
           residual connection, and transfer learning, which reuses a network trained on one large dataset for a new task with
           few labels. Both are demonstrated on the digits, where they run on a CPU in seconds, and then shown in the form used on
           real photographs.'''),
        H('A short history in five networks'),
        TABLE(['Network', 'Year', 'What it added'], [
            ['LeNet-5', '1998', 'convolution, pooling and a dense classifier, trained end to end to read handwritten digits'],
            ['AlexNet', '2012', 'a far larger network, about 60 million parameters, trained on GPUs with ReLU and dropout; it won the ImageNet challenge by a wide margin'],
            ['VGG', '2014', 'depth from uniform stacks of 3 by 3 convolutions; simple, but about 140 million parameters'],
            ['GoogLeNet', '2014', '1 by 1 convolutions to reduce channels cheaply and global average pooling instead of large dense layers: about 4 million parameters'],
            ['ResNet', '2015', 'residual connections, which made networks of over 100 layers trainable'],
        ]),
        P('''The thread running through the table is depth. Deeper networks can compose more levels of patterns, and each generation
           found a way to train deeper ones without an explosion in parameters or a collapse in trainability. After ResNet, the
           ideas diversified: towards efficient networks small enough for phones, and, from 2020, towards vision transformers,
           which apply the attention mechanism of modules 4 and 5 to patches of an image. Residual connections survived every one
           of these changes.'''),
        H('The degradation problem'),
        P('''Kaiming He and colleagues observed something puzzling: beyond a certain depth, adding layers to a plain convolutional
           network made its training error worse, not only its validation error. Overfitting cannot explain a worse fit to the
           training data, and a deeper network could in principle copy the shallower one and set its extra layers to the identity.
           The problem is optimisation: long stacks of layers are hard for gradient descent to train, partly because of the
           vanishing gradients of lesson 3. Their fix was to make the identity the default. A residual block computes its input
           plus a learned correction, so a block that has learned nothing passes its input through unchanged, and the gradient
           flows back through the addition untouched.'''),
        F(r'\mathbf{y} = \mathbf{x} + \mathcal{F}(\mathbf{x}), \qquad \frac{\partial \mathbf{y}}{\partial \mathbf{x}} = I + \frac{\partial \mathcal{F}}{\partial \mathbf{x}}',
          (r'\mathcal{F}', 'the block\'s layers, which learn a correction to their input'),
          (r'I', 'the identity matrix: the gradient path through the shortcut')),
        P('''The experiment builds two networks of the same size, 30 hidden layers of 64 units each, one plain and one with a residual
           connection around every layer. It measures the gradient that reaches the first layer before training, then trains both
           with Adam for 20 epochs and reports their training loss and validation accuracy.'''),
        CODE('python', DEEP + '''
for residual in (False, True):
    print("residual" if residual else "plain", "network parameters:", sum(p.numel() for p in deep_net(residual).parameters()))
''', result='''
            plain network parameters: 129610
            residual network parameters: 129610
            ''', run=True, chain=True, env='DL'),
        P('''Both networks have exactly 129,610 parameters: the shortcuts add none. The experiment below differs between them only in
           the addition inside each block.'''),
        CODE('python', '''
for residual in (False, True):
    torch.manual_seed(0)
    model = deep_net(residual)
    loss_fn(model(images[train_idx]), labels[train_idx]).backward()
    first_grad = model[1].weight.grad.norm().item()
    model.zero_grad()
    fit(model, model.parameters(), train_idx, labels[train_idx], epochs=20)
    with torch.no_grad():
        train_loss = loss_fn(model(images[train_idx]), labels[train_idx]).item()
        accuracy = (model(images[val_idx]).argmax(dim=1) == labels[val_idx]).float().mean().item()
    print(f"{'residual' if residual else 'plain':8}  first-layer gradient before training {first_grad:.1e}  "
          f"training loss after 20 epochs {train_loss:.3f}  validation accuracy {accuracy:.3f}")
''', leaf=True, result='''
            plain     first-layer gradient before training 9.1e-13  training loss after 20 epochs 2.301  validation accuracy 0.082
            residual  first-layer gradient before training 3.5e+02  training loss after 20 epochs 0.019  validation accuracy 0.956
            ''', run=True, chain=True, env='DL'),
        P('''The plain network's first layer receives a gradient of about 1e-12: by the time the error signal has passed back through
           30 layers, almost nothing is left of it. After 20 epochs its training loss is still 2.30, which is ln 10, the loss of
           uniform guessing, and its validation accuracy of 8% is chance. It has not learned at all. The residual network,
           identical except for the shortcuts, reaches a training loss of 0.019 and 95.6% validation accuracy. Notice its
           starting gradient, about 350: the opposite problem. Without normalisation, each block adds a non-negative ReLU output to
           its input, so activations, and with them gradients, grow with depth. Adam, which scales every parameter's step by the
           typical size of its gradient, copes with that; plain gradient descent at the same learning rate would not. Real ResNets
           therefore pair the shortcuts with batch normalisation, and are often initialised so that every block starts as an exact
           identity.'''),
        H('Residual blocks in convolutional networks'),
        P('''In a convolutional ResNet, each block holds two 3 by 3 convolutions, each followed by batch normalisation, with a ReLU
           between them and another after the addition. The shortcut is a plain identity when the block keeps the number of channels
           and the resolution. When a block changes either, for example doubling the channels while halving the resolution with a
           stride of 2, the input no longer has the shape of the output, and the shortcut becomes a 1 by 1 convolution with the same
           stride, a projection that matches the shapes so that the two can be added.'''),
        CODE('python', '''
class ResidualBlock(nn.Module):
    def __init__(self, c_in, c_out, stride=1):
        super().__init__()
        self.conv1 = nn.Conv2d(c_in, c_out, 3, stride=stride, padding=1, bias=False)
        self.bn1 = nn.BatchNorm2d(c_out)
        self.conv2 = nn.Conv2d(c_out, c_out, 3, padding=1, bias=False)
        self.bn2 = nn.BatchNorm2d(c_out)
        self.shortcut = nn.Identity()
        if stride != 1 or c_in != c_out:                     # match shapes with a 1 x 1 projection
            self.shortcut = nn.Sequential(nn.Conv2d(c_in, c_out, 1, stride=stride, bias=False), nn.BatchNorm2d(c_out))

    def forward(self, x):
        out = torch.relu(self.bn1(self.conv1(x)))
        out = self.bn2(self.conv2(out))
        return torch.relu(out + self.shortcut(x))


x = torch.randn(2, 16, 8, 8)
for c_in, c_out, stride in [(16, 16, 1), (16, 32, 2)]:
    block = ResidualBlock(c_in, c_out, stride)
    print(f"{c_in} -> {c_out} channels, stride {stride}: output {tuple(block(x).shape)}, "
          f"parameters {sum(p.numel() for p in block.parameters())}, shortcut {block.shortcut.__class__.__name__}")
''', leaf=True, result='''
            16 -> 16 channels, stride 1: output (2, 16, 8, 8), parameters 4672, shortcut Identity
            16 -> 32 channels, stride 2: output (2, 32, 4, 4), parameters 14528, shortcut Sequential
            ''', run=True, chain=True, env='DL'),
        P('''The first block keeps the shape and uses the identity shortcut; the second halves the resolution to 4 by 4, doubles the
           channels to 32 and needs a projection. Stacking such blocks in stages, with the resolution halved and the channels
           doubled at the start of each stage, gives the ResNet family: ResNet-18 has four stages of two blocks each.'''),
        H('1 by 1 convolutions and global average pooling'),
        P('''Two smaller ideas from the same period appear in almost every modern network. A 1 by 1 convolution looks at a single
           position but all its channels, so it acts as a dense layer applied at every position: a cheap way to change the number
           of channels, used for the projection shortcut above and in the bottleneck blocks of deeper ResNets. Global average
           pooling replaces the large dense layers at the end of older networks: each final feature map is averaged to one number,
           so a network ending in 512 maps of 7 by 7 hands the classifier 512 values rather than 25,088. The code compares the
           parameters of the two kinds of classifier head for 1,000 classes.'''),
        CODE('python', '''
flatten_head = 1000 * (512 * 7 * 7 + 1)      # dense layer on all flattened feature-map values
pooled_head = 1000 * (512 + 1)               # dense layer after global average pooling
print(f"flatten then dense: {flatten_head:,} parameters")
print(f"average pool then dense: {pooled_head:,} parameters")
''', result='''
            flatten then dense: 25,089,000 parameters
            average pool then dense: 513,000 parameters
            ''', run=True),
        P('''Pooling first cuts the head from about 25 million parameters to about half a million, and it also lets the same network
           accept images of different sizes, since the average is taken over whatever spatial size reaches it.'''),
        H('Transfer learning'),
        P('''Training a ResNet from scratch takes over a million labelled images. Most real projects have a few hundred or a few
           thousand: photographs of date palms with and without a disease, scans of handwritten registry forms, drone images of
           irrigated plots along the river. Transfer learning starts instead from a network already trained on a large dataset,
           usually ImageNet, and adapts it. The early layers of such a network detect edges, colours and textures that are useful
           for almost any images, and the later layers detect more specific parts; only the final classifier is truly specific to
           the original thousand classes. There are two main ways to reuse it. Feature extraction freezes the pretrained layers and
           trains only a new final layer. Fine-tuning also updates some or all of the pretrained layers, with a smaller learning
           rate so that the useful features are adjusted rather than destroyed.'''),
        P('''The experiment imitates this on the digits. A small convolutional network is pretrained on all the images of digits 0
           to 4. The new task is to recognise digits 5 to 9 from only 5 or 20 labelled examples of each. Four approaches are
           compared over three random draws of the small training set, all trained for 100 epochs: training the whole network from
           scratch; training only a new head on frozen random features, a control that shows what an untrained network's features
           are worth; feature extraction, the same but with the pretrained features; and fine-tuning the whole pretrained network.
           Each is evaluated on all the remaining images of 5 to 9.'''),
        CODE('python', '''
def features():
    return nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
                         nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2), nn.Flatten())


source = torch.where(labels < 5)[0]                       # the large task: every image of the digits 0 to 4
torch.manual_seed(0)
backbone = features()
source_model = nn.Sequential(backbone, nn.Linear(128, 5))
fit(source_model, source_model.parameters(), source, labels[source], epochs=20)
pretrained = {k: v.clone() for k, v in backbone.state_dict().items()}

target_pool = np.where(digits.target >= 5)[0]            # the new task: digits 5 to 9, few labels
methods = ["from scratch", "frozen random features", "feature extraction", "fine-tuning"]
for per_class in (5, 20):
    results = {m: [] for m in methods}
    for seed in range(3):
        rng = np.random.default_rng(seed)
        chosen = np.concatenate([rng.choice(np.where(digits.target == c)[0], per_class, replace=False) for c in range(5, 10)])
        rows, test = torch.tensor(chosen), torch.tensor(np.setdiff1d(target_pool, chosen))
        targets = labels[rows] - 5
        for method in methods:
            torch.manual_seed(seed)
            base = features()
            if method in ("feature extraction", "fine-tuning"):
                base.load_state_dict(pretrained)
            model = nn.Sequential(base, nn.Linear(128, 5))
            if method in ("frozen random features", "feature extraction"):  # frozen layers: train the head only
                for p in base.parameters():
                    p.requires_grad_(False)
                fit(model, model[1].parameters(), rows, targets, epochs=100, seed=seed)
            else:
                fit(model, model.parameters(), rows, targets, epochs=100, seed=seed)
            with torch.no_grad():
                results[method].append((model(images[test]).argmax(dim=1) == labels[test] - 5).float().mean().item())
    print(f"{per_class} examples per class:")
    for method, values in results.items():
        print(f"  {method:23} {np.mean(values):.3f}")
''', result='''
            5 examples per class:
              from scratch            0.918
              frozen random features  0.832
              feature extraction      0.832
              fine-tuning             0.902
            20 examples per class:
              from scratch            0.961
              frozen random features  0.877
              feature extraction      0.915
              fine-tuning             0.952
            ''', run=True, chain=True, env='DL'),
        P('''The results are a useful surprise. With 5 labelled images per class, training the whole network from scratch reaches
           91.8%, fine-tuning the pretrained network 90.2%, and training a new head on frozen features 83.2%, whether those features
           were pretrained or random. With 20 per class the pretrained features do beat random ones, 91.5% against 87.7%, but
           training from scratch still leads at 96.1%, with fine-tuning close behind at 95.2%. Individual runs vary by several
           points, so small differences mean little.'''),
        P('''Two lessons follow. First, even random convolutional features are informative, so a claim that pretrained features help
           must be checked against that baseline, not against nothing. Second, transfer did not beat training from scratch here
           because the conditions that make it valuable are absent: the network has about 5,000 parameters, so a few dozen images
           are enough to train it, and its pretraining data, about 900 images of five other digits, is hardly larger or more varied
           than the new task. Transfer pays off in the opposite situation, when the network is far too large to train from a few
           hundred labels and its pretraining data is vastly larger and more varied: ResNet-18 has about 11 million parameters and
           was pretrained on over a million photographs. Either way, transfer learning is a hypothesis to test against a
           from-scratch baseline, not a guarantee.'''),
        H('Transfer learning on photographs'),
        P('''On real photographs, where those conditions hold, the procedure is the same, with a network pretrained on ImageNet
           downloaded from torchvision, PyTorch's companion library for vision. The code below is not run here: it needs pip install torchvision and downloads about
           45 MB of weights on first use. It loads ResNet-18, takes the preprocessing that the weights expect, freezes the network
           and replaces its final layer with one for four classes. A second stage then unfreezes the last stage of the network and
           fine-tunes it with a learning rate ten times smaller than the new head's.'''),
        CODE('python', '''
import torch
from torch import nn
from torchvision.models import resnet18, ResNet18_Weights

weights = ResNet18_Weights.DEFAULT
model = resnet18(weights=weights)
preprocess = weights.transforms()                 # resizing and normalisation that match the pretraining

for p in model.parameters():                      # stage 1, feature extraction: freeze everything...
    p.requires_grad = False
model.fc = nn.Linear(model.fc.in_features, 4)     # ...and replace the head, here for four classes
optimizer = torch.optim.AdamW(model.fc.parameters(), lr=1e-3)
# ... train the head for a few epochs ...

for p in model.layer4.parameters():               # stage 2, fine-tuning: unfreeze the last stage
    p.requires_grad = True
optimizer = torch.optim.AdamW([
    {"params": model.fc.parameters(), "lr": 1e-3},
    {"params": model.layer4.parameters(), "lr": 1e-4},
])
'''),
        P('''Three details matter in practice. Images must go through the same preprocessing as during pretraining, here resizing and
           normalising with ImageNet's channel means and standard deviations, or the pretrained features receive inputs they have
           never seen. The model must be in evaluation mode for validation, because ResNet uses batch normalisation. And the
           licence of the pretrained weights and of the dataset they came from must allow your use; torchvision documents both for
           each model.'''),
        H('When transfer helps, and when it does not'),
        P('''Transfer works best when the new images resemble the pretraining images and labels are scarce. Photographs of plants,
           vehicles or buildings are close to ImageNet; X-rays, satellite bands beyond red, green and blue, or microscope slides
           are further away, and then fine-tuning more of the network, or starting from a network pretrained on similar imagery,
           helps more. With many labels and a very different domain, training from scratch can match or beat transfer. As always,
           a validation set that reflects the real conditions is the judge: if the photographs will be taken on phones in the
           field, validate on phone photographs from the field, not on curated images from a website.'''),
        H('Common mistakes'),
        LIST(
            'Skipping the pretrained model\'s preprocessing, so its features receive inputs on the wrong scale.',
            'Fine-tuning with the full learning rate, which overwrites the pretrained features in the first epochs.',
            'Forgetting to pass only trainable parameters to the optimiser, or freezing the wrong layers.',
            'Adding a projection shortcut where none is needed, or omitting it when shapes change, which raises a shape error.',
            'Trusting results from validation images that differ from the images the model will meet in use.',
        ),
        EX('ex1', 'Freeze and count',
           'Freeze a network except its head and count what will train.',
           '''Build nn.Sequential(Conv2d(1, 16, 3, padding=1), ReLU, MaxPool2d(2), Conv2d(16, 32, 3, padding=1), ReLU, MaxPool2d(2),
              Flatten, Linear(128, 5)). Freeze every parameter except those of the final Linear layer. Print the number of trainable
              parameters, then the number of frozen ones.''',
           solution='''
from torch import nn

model = nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
                      nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
                      nn.Flatten(), nn.Linear(128, 5))
for p in model.parameters():
    p.requires_grad = False
for p in model[-1].parameters():
    p.requires_grad = True
print(sum(p.numel() for p in model.parameters() if p.requires_grad))
print(sum(p.numel() for p in model.parameters() if not p.requires_grad))
''',
           expected='''
            645
            4800
            ''',
           hint='Freeze everything first, then unfreeze model[-1].',
           hints=['Count with sum(p.numel() for p in model.parameters() if p.requires_grad).'],
           checks=['p.requires_grad = False', 'model[-1].parameters()'],
           starter='''
from torch import nn
''',
           explanation='''Only the head trains: 128 x 5 weights and 5 biases, 645 parameters. The two convolutions, 160 and 4,640
              parameters, stay fixed, which is feature extraction.''',
           env='DL'),
        EX('ex2', 'Why the shortcut keeps gradients alive',
           'Compare gradient products through plain and residual stacks.',
           '''Model 20 layers, each of which multiplies its input by a small slope. Draw the slopes with
              np.random.default_rng(0).normal(0, 0.1, size=20). In a plain stack, the gradient from the output back to the input is
              the product of the slopes; with residual connections each layer contributes 1 plus its slope. Print the plain product
              in scientific notation with one decimal and the residual product rounded to 3 decimals.''',
           solution='''
import numpy as np

slopes = np.random.default_rng(0).normal(0, 0.1, size=20)
plain = np.prod(slopes)
residual = np.prod(1 + slopes)
print(f"{plain:.1e}")
print(round(float(residual), 3))
''',
           expected='''
            -2.1e-27
            0.639
            ''',
           hint='np.prod multiplies all the elements of an array.',
           hints=['The residual factor for each layer is 1 + slope.'],
           checks=['np.prod(slopes)', 'np.prod(1 + slopes)'],
           starter='''
import numpy as np

slopes = np.random.default_rng(0).normal(0, 0.1, size=20)
''',
           explanation='''Twenty slopes of typical size 0.1 multiply to about -2e-27: in a plain stack, the gradient has vanished.
              Adding 1 to each factor keeps the product of order one, here 0.639, so the signal still reaches the first layer. Real
              layers are matrices rather than numbers, but the shortcut contributes the identity in the same way.'''),
        SUMMARY(
            'From LeNet to ResNet, progress came from training deeper networks without exploding parameters.',
            'Residual blocks add their input to a learned correction, so gradients reach early layers through the shortcut.',
            'Projection shortcuts, 1 by 1 convolutions, match shapes when channels or resolution change.',
            'Global average pooling shrinks the classifier head and frees the input size.',
            'Transfer learning reuses pretrained features: freeze and train a new head, then fine-tune with smaller learning rates.',
        ),
    ])
