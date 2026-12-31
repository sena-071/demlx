"""Deep Learning, module 3: convolutional networks. Lesson 7 runs in NumPy; lessons 8 and 9, in
dl_m3_torch.py, run in the DL environment (PyTorch on CPU), picked with DEMLX_PY_DL."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, F, FIG, EX, Q, lesson, quiz
from dl_m3_torch import L8, L9

M = ('dl-m3', 'Convolutional Networks')

CONV = '''
import numpy as np
from sklearn.datasets import load_digits

digits = load_digits()
image = digits.images[0]                     # an 8 x 8 handwritten 0, intensities 0 to 16


def conv2d(image, kernel, stride=1, padding=0):
    """Slide the kernel over the image; each output is the sum of an elementwise product."""
    if padding:
        image = np.pad(image, padding)
    k = kernel.shape[0]
    size = (image.shape[0] - k) // stride + 1
    out = np.zeros((size, size))
    for i in range(size):
        for j in range(size):
            patch = image[i * stride:i * stride + k, j * stride:j * stride + k]
            out[i, j] = np.sum(patch * kernel)
    return out


vertical_edges = np.array([[-1, 0, 1],
                           [-2, 0, 2],
                           [-1, 0, 1]])           # responds where intensity rises from left to right
horizontal_edges = vertical_edges.T              # responds where intensity rises from top to bottom
'''

L7 = lesson(
    'dl-l7', 'Convolutions: Seeing Local Patterns', 'dl-m3',
    objectives=[
        'Explain why dense layers suit images poorly, in terms of parameters, locality and translation',
        'Compute a convolution by hand and in NumPy, including padding and stride, and predict output sizes',
        'Count the parameters of convolutional layers with several channels',
        'Explain pooling, receptive fields and translation equivariance, and verify them numerically',
    ],
    prerequisites=['Lessons 1 to 6 of this course', 'NumPy arrays and slicing'],
    references=[
        ('cs231n-cnn', 'Convolutional neural networks: architectures, convolution and pooling'),
        ('lecun-cnn', 'Gradient-based learning applied to document recognition'),
        ('dl-book', 'Chapter 9: convolutional networks'),
        ('d2l', 'Convolutional neural networks: padding, stride, channels, pooling'),
        ('torch-conv2d', 'Conv2d: shapes and the output size formula'),
    ],
    blocks=[
        P('''A photograph from a phone has millions of pixel values, and the network that classifies it has to cope with three
           facts about images. Nearby pixels are related and distant ones mostly are not. The same pattern, an edge, an eye, a
           grain of millet, can appear anywhere in the frame. And patterns are built from smaller patterns: edges form textures,
           textures form parts, parts form objects. Dense layers ignore all three. Convolutional networks, developed by Yann LeCun
           and colleagues for reading handwritten digits and postcodes, build them in. This lesson takes the convolution apart in
           NumPy on scikit-learn's 8 by 8 digits; lesson 8 trains convolutional networks in PyTorch; lesson 9 covers the
           architectures and transfer learning used in practice.'''),
        H('Why dense layers struggle with images'),
        P('''Consider a modest colour image of 224 by 224 pixels: 224 x 224 x 3 = 150,528 inputs. A dense layer with 1,000 units needs
           150 million weights for that first layer alone, each connecting one pixel to one unit, so that learning that a vertical
           edge matters in the top-left corner teaches the network nothing about vertical edges elsewhere. Shift the object by a
           few pixels and different weights see it. The network must learn the same detector separately at every position, from
           examples that happen to show it there, which wastes both parameters and data.'''),
        H('The convolution'),
        P('''A convolutional layer instead slides a small grid of weights, the kernel or filter, across the image. At each position
           it multiplies the kernel elementwise with the patch of image underneath and sums the products into one output value.
           The grid of outputs is a feature map: it records how strongly the pattern encoded by the kernel appears at each
           location. Deep learning libraries actually compute cross-correlation, which does not flip the kernel as the
           mathematical convolution does; since the kernel is learned, the difference does not matter, and the name stuck.'''),
        F(r'(I \star K)[i, j] = \sum_{m=0}^{k-1}\sum_{n=0}^{k-1} I[i + m,\, j + n]\; K[m, n]',
          (r'I', 'the input image or feature map'),
          (r'K', 'the k by k kernel of learned weights'),
          (r'i, j', 'the position of the output value')),
        P('''The code implements this definition with two loops and applies a classic hand-designed kernel, the Sobel filter for
           vertical edges, to the first digit in the dataset, a zero. Positive outputs mark places where the image brightens from
           left to right, negative ones where it darkens.'''),
        CODE('python', CONV + '''
print(image.astype(int))
print(conv2d(image, vertical_edges).astype(int))
''', result='''
            [[ 0  0  5 13  9  1  0  0]
             [ 0  0 13 15 10 15  5  0]
             [ 0  3 15  2  0 11  8  0]
             [ 0  4 12  0  0  8  8  0]
             [ 0  5  8  0  0  9  8  0]
             [ 0  4 11  0  1 12  7  0]
             [ 0  2 14  5 10 12  0  0]
             [ 0  0  6 13 10  0  0  0]]
            [[ 46  42 -17  -3 -11 -42]
             [ 55   9 -45  26  19 -45]
             [ 47 -14 -47  34  32 -36]
             [ 39 -18 -38  38  30 -38]
             [ 44 -10 -32  40  10 -45]
             [ 45  15 -14  13 -24 -36]]
            ''', run=True, chain=True),
        P('''The 8 by 8 image gives a 6 by 6 feature map: a 3 by 3 kernel fits in only 6 positions along each side. Read along a
           middle row and the signs alternate, positive, negative, positive, negative: each of the zero's two vertical strokes
           produces a positive response at its left edge, where the image brightens, and a negative one at its right edge, where it
           darkens. The largest values, around 50 in size, lie along the outer edges of the ring. One kernel of nine weights has
           found the vertical strokes everywhere in the image. A convolutional network learns its kernels from data instead of
           having them designed, but the first layer of a trained network typically contains many that look like these edge
           detectors.'''),
        CODE('python', '''
import matplotlib.pyplot as plt

maps = [("the digit", image, "Greys"),
        ("vertical-edge kernel", conv2d(image, vertical_edges, padding=1), "RdBu_r"),
        ("horizontal-edge kernel", conv2d(image, horizontal_edges, padding=1), "RdBu_r")]
fig, axes = plt.subplots(1, 3, figsize=(9, 3.2))
for ax, (title, values, cmap) in zip(axes, maps):
    limit = np.abs(values).max()
    ax.imshow(values, cmap=cmap, vmin=-limit if cmap != "Greys" else 0, vmax=limit)
    ax.set(title=title, xticks=[], yticks=[])
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
fig.suptitle("Feature maps: red where intensity rises, blue where it falls", fontsize=11)
''', result='', run=True, chain=True, figure='dl-conv-features'),
        FIG('dl-conv-features', 'Three square panels side by side. The first shows the handwritten zero in grey, a ring of dark pixels on a light background. The second shows the vertical-edge feature map: from left to right, a red column at the outer left edge of the ring, a blue column just inside it, red again at the inner edge of the right side and blue at the outer right edge. The third shows the horizontal-edge feature map with the same alternation from top to bottom: red along the top of the ring, blue just below it, red above the bottom stroke and blue along the bottom edge.',
            '''Two edge kernels applied to a handwritten zero. Each feature map lights up where its pattern occurs, with sign showing the direction of the change.'''),
        H('Padding, stride and output size'),
        P('''Two settings control the size of the output. Padding adds a border of zeros around the input so that the kernel can be
           centred on edge pixels; with a 3 by 3 kernel, a padding of one keeps the output the same size as the input, which is
           why the figure's maps are 8 by 8. Stride is the step between kernel positions; a stride of two roughly halves each side
           and quarters the computation of later layers. The output size follows from counting how many positions fit.'''),
        F(r'n_{\text{out}} = \left\lfloor \frac{n + 2p - k}{s} \right\rfloor + 1',
          (r'n', 'the input height or width'),
          (r'p', 'the padding on each side'),
          (r'k', 'the kernel size'),
          (r's', 'the stride')),
        CODE('python', '''
def output_size(n, k, stride=1, padding=0):
    return (n + 2 * padding - k) // stride + 1


for k, stride, padding in [(3, 1, 0), (3, 1, 1), (3, 2, 1), (5, 1, 2), (2, 2, 0)]:
    predicted = output_size(8, k, stride, padding)
    actual = conv2d(image, np.ones((k, k)), stride, padding).shape[0]
    print(f"k={k} stride={stride} padding={padding}: formula {predicted}, computed {actual}")
''', result='''
            k=3 stride=1 padding=0: formula 6, computed 6
            k=3 stride=1 padding=1: formula 8, computed 8
            k=3 stride=2 padding=1: formula 4, computed 4
            k=5 stride=1 padding=2: formula 8, computed 8
            k=2 stride=2 padding=0: formula 4, computed 4
            ''', run=True, chain=True),
        P('''The formula agrees with the computed shapes in every case. The floor matters when the stride does not divide evenly: the
           last partial step is dropped, and the pixels it would have covered never reach the output, a reason to choose sizes
           that divide cleanly. The documentation of PyTorch's Conv2d gives the same formula, extended with a dilation term for
           kernels with gaps between their weights.'''),
        H('Channels and parameter counts'),
        P('''Real inputs have several channels, red, green and blue for a photograph, and each layer produces many feature maps, one
           per learned kernel. A kernel therefore spans all input channels: with C_in input channels, each kernel is a block of
           C_in x k x k weights, and its output at a position sums over all of them. A layer with C_out such kernels, each with a
           bias, has the parameter count below, which does not depend on the size of the image at all.'''),
        F(r'\text{parameters} = C_{\text{out}} \times (C_{\text{in}} \times k \times k + 1)',
          (r'C_{\text{in}}, C_{\text{out}}', 'the numbers of input and output channels'),
          (r'k', 'the kernel size')),
        CODE('python', '''
def conv_params(c_in, c_out, k):
    return c_out * (c_in * k * k + 1)


def dense_params(n_in, n_out):
    return n_out * (n_in + 1)


print("3x3 conv, 3 -> 64 channels:     ", conv_params(3, 64, 3))
print("3x3 conv, 64 -> 128 channels:   ", conv_params(64, 128, 3))
print("dense, 224x224x3 image -> 1000: ", dense_params(224 * 224 * 3, 1000))
''', result='''
            3x3 conv, 3 -> 64 channels:      1792
            3x3 conv, 64 -> 128 channels:    73856
            dense, 224x224x3 image -> 1000:  150529000
            ''', run=True, chain=True),
        P('''A first convolutional layer with 64 kernels needs under two thousand parameters for an image of any size, against over
           150 million for the dense layer. Two ideas produce the saving: local connectivity, since each output depends only on a
           small patch, and weight sharing, since the same kernel is used at every position. Convolutional layers are still
           expensive in computation, because every weight is used at every position: compute grows with image size even though
           parameters do not.'''),
        H('Pooling'),
        P('''Pooling layers shrink feature maps by summarising small windows. Max pooling with a 2 by 2 window and stride 2 keeps the
           largest value in each window and halves each side; it has no parameters. Its effect is to keep the evidence that a
           pattern is present somewhere in the window while discarding exactly where, which makes the representation tolerant of
           small shifts and reduces the computation of later layers. Average pooling, which keeps the mean, is used in particular
           at the end of modern networks, where global average pooling reduces each whole feature map to a single number.'''),
        CODE('python', '''
def max_pool(feature_map, size=2):
    h = feature_map.shape[0] // size
    windows = feature_map[:h * size, :h * size].reshape(h, size, h, size)
    return windows.max(axis=(1, 3))


edges = conv2d(image, vertical_edges, padding=1)
print(max_pool(edges).astype(int))
''', result='''
            [[ 46  42  -3  -5]
             [ 55   9  34 -29]
             [ 44 -10  40 -22]
             [ 45  29  13   0]]
            ''', run=True, chain=True),
        P('''The 8 by 8 map of vertical edges becomes 4 by 4. The reshape splits each axis into blocks of two and takes the maximum
           within each block, a vectorised alternative to loops that is worth recognising, since the same trick appears in many
           NumPy implementations.'''),
        H('Translation equivariance'),
        P('''Convolution has a property dense layers lack: shifting the input shifts the output by the same amount. Mathematicians call
           this equivariance to translation, and it is what lets one kernel detect its pattern anywhere. The code shifts the digit one
           pixel to the right, filling the vacated column with zeros, and checks that the feature map moves by exactly one column,
           apart from the border, where the shifted image loses a column and gains a blank one.'''),
        CODE('python', '''
shifted = np.zeros_like(image)
shifted[:, 1:] = image[:, :-1]
original_map = conv2d(image, vertical_edges)
shifted_map = conv2d(shifted, vertical_edges)
print("feature map shifted by one column:", np.allclose(shifted_map[:, 1:], original_map[:, :-1]))
''', result='''
            feature map shifted by one column: True
            ''', run=True, chain=True),
        P('''Equivariance in the convolutional layers, combined with pooling, gives approximate invariance in the final prediction:
           the network's answer changes little when the digit moves. Lesson 8 measures this directly by shifting validation images
           and comparing a convolutional network with the dense network of lesson 5.'''),
        H('Receptive fields'),
        P('''Each output of a 3 by 3 convolution sees a 3 by 3 patch of its input. Stack a second 3 by 3 layer on top and each of its
           outputs sees a 5 by 5 patch of the original image; a third sees 7 by 7. The region of the input that can influence an
           output is its receptive field, and it grows with depth, faster after pooling or strided layers, which multiply the step
           between positions. This is how a network of small kernels builds detectors for large patterns: early layers see edges,
           deeper layers see combinations of edges spread over a wider area. It is also why the VGG networks replaced large
           kernels with stacks of 3 by 3 ones: two 3 by 3 layers cover the same 5 by 5 field as one 5 by 5 layer, with fewer
           parameters and an extra non-linearity.'''),
        F(r'r_\ell = r_{\ell-1} + (k_\ell - 1)\, j_{\ell-1}, \qquad j_\ell = j_{\ell-1}\, s_\ell, \qquad r_0 = j_0 = 1',
          (r'r_\ell', 'the receptive field after layer l, in input pixels'),
          (r'j_\ell', 'the distance in input pixels between neighbouring outputs of layer l'),
          (r'k_\ell, s_\ell', 'the kernel size and stride of layer l')),
        CODE('python', '''
def receptive_field(layers):
    r, jump = 1, 1
    for name, k, stride in layers:
        r, jump = r + (k - 1) * jump, jump * stride
        print(f"{name:8} receptive field {r:2d} pixels, step {jump}")


receptive_field([("conv 3x3", 3, 1), ("conv 3x3", 3, 1), ("pool 2x2", 2, 2), ("conv 3x3", 3, 1), ("pool 2x2", 2, 2)])
''', result='''
            conv 3x3 receptive field  3 pixels, step 1
            conv 3x3 receptive field  5 pixels, step 1
            pool 2x2 receptive field  6 pixels, step 2
            conv 3x3 receptive field 10 pixels, step 2
            pool 2x2 receptive field 12 pixels, step 4
            ''', run=True, chain=True),
        P('''After two convolutions each output sees 5 by 5 pixels; the pooling layer doubles the step, so the next 3 by 3 convolution
           widens the field by 4 rather than 2. For the 8 by 8 digits, a few layers already see the whole image.'''),
        H('Convolution without loops'),
        P('''Python loops are far too slow for real images. Libraries rearrange the computation into one large matrix multiplication:
           every patch is unrolled into a row, the kernels into columns, and a single product computes every output of every
           kernel, a technique called im2col. NumPy's sliding_window_view produces the patches without copying data, and einsum
           then multiplies and sums. The result matches the loop exactly.'''),
        CODE('python', '''
from numpy.lib.stride_tricks import sliding_window_view

patches = sliding_window_view(image, (3, 3))                  # shape (6, 6, 3, 3): one 3 x 3 patch per position
fast = np.einsum("ijmn,mn->ij", patches, vertical_edges)
print(patches.shape, np.array_equal(fast, conv2d(image, vertical_edges)))
''', result='''
            (6, 6, 3, 3) True
            ''', run=True, chain=True),
        P('''The patches array has shape (6, 6, 3, 3): one 3 by 3 patch for each of the 36 output positions, all of them views into
           the original image rather than copies. Deep learning libraries go further, choosing among several algorithms for each
           layer's sizes, including ones based on the fast Fourier transform for large kernels, which is why their convolutions
           run thousands of times faster than the loop while computing the same numbers.'''),
        H('Convolutions beyond photographs'),
        P('''The same operation applies wherever data is arranged on a grid with local structure. One-dimensional convolutions slide
           along time series and audio, for instance over a day of electricity readings from a solar mini-grid, to detect local
           shapes such as spikes and drops. Two-dimensional convolutions handle satellite and drone imagery, where crop fields,
           flooded areas along the Senegal River or the spread of dunes are spatial patterns. Three-dimensional ones handle video
           and medical scans. Text was long processed with one-dimensional convolutions too, before the attention mechanisms of
           module 4 took over.'''),
        H('Common mistakes'),
        LIST(
            'Forgetting padding and losing a border of pixels at every layer, until the maps vanish.',
            'Choosing strides and sizes that do not divide evenly, so the last row and column are silently dropped.',
            'Counting convolution parameters with the image size; they depend only on channels and kernel size.',
            'Assuming pooling makes a network fully invariant to shifts; it tolerates small shifts only.',
            'Flattening feature maps and computing the next dense layer\'s input size by guesswork instead of from shapes.',
        ),
        EX('ex1', 'Output sizes through a network',
           'Track the spatial size of a feature map through several layers.',
           '''Starting from a 32 by 32 image, apply in order: a 5 by 5 convolution with stride 1 and no padding; a 2 by 2 max pool with
              stride 2; a 3 by 3 convolution with stride 1 and padding 1; a 3 by 3 convolution with stride 2 and padding 1. Using the
              output size formula, print the size after each layer as a list.''',
           solution='''
def output_size(n, k, stride=1, padding=0):
    return (n + 2 * padding - k) // stride + 1


n, sizes = 32, []
for k, stride, padding in [(5, 1, 0), (2, 2, 0), (3, 1, 1), (3, 2, 1)]:
    n = output_size(n, k, stride, padding)
    sizes.append(n)
print(sizes)
''',
           expected='''
            [28, 14, 14, 7]
            ''',
           hint='A pooling layer follows the same formula, with its window as k.',
           hints=['Use (n + 2 * padding - k) // stride + 1 and feed each result into the next layer.'],
           checks=['(n + 2 * padding - k) // stride + 1'],
           starter='''
n = 32
''',
           explanation='''The 5 by 5 convolution loses two pixels on each side (28), pooling halves the size (14), padding keeps it at
              14, and the strided convolution halves it again, rounding down: (14 + 2 - 3) // 2 + 1 = 7.'''),
        EX('ex2', 'Parameters of a small CNN',
           'Count the parameters of a convolutional network layer by layer.',
           '''A network for 28 by 28 greyscale images has: a 3 by 3 convolution from 1 to 8 channels; a 3 by 3 convolution from 8 to 16
              channels; then, after pooling has reduced the maps to 7 by 7, a dense layer from the flattened 16 x 7 x 7 values to 10
              classes. Every layer has biases. Print the parameter count of each of the three layers as a list, then the total.''',
           solution='''
def conv_params(c_in, c_out, k):
    return c_out * (c_in * k * k + 1)


layers = [conv_params(1, 8, 3), conv_params(8, 16, 3), 10 * (16 * 7 * 7 + 1)]
print(layers)
print(sum(layers))
''',
           expected='''
            [80, 1168, 7850]
            9098
            ''',
           hint='A convolution has c_out * (c_in * k * k + 1) parameters.',
           hints=['The dense layer has 10 outputs, each with 16 * 7 * 7 weights and one bias.'],
           checks=['c_out * (c_in * k * k + 1)', '16 * 7 * 7'],
           starter='''
def conv_params(c_in, c_out, k):
    pass
''',
           explanation='''8 x (1 x 9 + 1) = 80 and 16 x (8 x 9 + 1) = 1,168 for the convolutions, and 10 x (784 + 1) = 7,850 for the
              dense layer. As in most small CNNs, the dense layer at the end holds most of the parameters.'''),
        SUMMARY(
            'Dense layers on images waste parameters and must relearn each pattern at every position.',
            'A convolution slides a small kernel over the input; output size is floor((n + 2p - k)/s) + 1.',
            'Parameters depend on channels and kernel size, not on image size: C_out x (C_in x k x k + 1).',
            'Convolution is translation equivariant; pooling adds tolerance to small shifts.',
            'Receptive fields grow with depth and stride, so stacks of small kernels see large patterns.',
        ),
    ])

LESSONS = [L7, L8, L9]

QUIZ = quiz('dl-m3-quiz', 'Module 3 quiz: convolutional networks', 'dl-m3', difficulty='Advanced', minutes=12, questions=[
    Q('mcq', 'What is the output size of a 3 by 3 convolution with stride 2 and padding 1 on a 15 by 15 input?',
      ['7', '8', '6', '15'], 1,
      '''(15 + 2 - 3) // 2 + 1 = 8.''',
      ('torch-conv2d', 'Shape: the output size formula')),
    Q('mcq', 'How many parameters does a 3 by 3 convolution from 16 to 32 channels with biases have?',
      ['4,608', '4,640', '288', '9,248'], 1,
      '''32 x (16 x 9 + 1) = 4,640.''',
      ('cs231n-cnn', 'Convolutional layer: parameter sharing')),
    Q('scenario', 'A team doubles the resolution of its input images. What happens to the number of parameters in the convolutional layers?',
      ['It quadruples', 'It does not change', 'It doubles', 'It halves'], 1,
      '''Kernels are shared across positions, so their count depends only on channels and kernel size; computation, however, grows.''',
      ('cs231n-cnn', 'Parameter sharing')),
    Q('true-false', 'True or false: shifting the input of a convolutional layer by one pixel shifts its feature maps by one pixel, away from the borders.',
      ['True', 'False'], 0,
      '''That is translation equivariance.''',
      ('dl-book', 'Section 9.2: equivariant representations')),
    Q('mcq', 'What receptive field do three stacked 3 by 3 convolutions with stride 1 have?',
      ['3 by 3', '7 by 7', '9 by 9', '27 by 27'], 1,
      '''Each layer adds k - 1 = 2 pixels: 1 + 2 + 2 + 2 = 7.''',
      ('cs231n-cnn', 'Prefer a stack of small filter convolutions')),
    Q('code-output', 'What does this print?',
      ['torch.Size([8, 16, 16, 16])', 'torch.Size([8, 16, 32, 32])', 'torch.Size([8, 3, 16, 16])', 'torch.Size([8, 16, 15, 15])'], 0,
      '''The convolution keeps 32 by 32 thanks to padding 1; pooling halves it to 16 by 16, with 16 channels.''',
      ('torch-conv2d', 'Shape'),
      code='''
        layer = nn.Sequential(nn.Conv2d(3, 16, 3, padding=1), nn.MaxPool2d(2))
        print(layer(torch.zeros(8, 3, 32, 32)).shape)
        ''', lang='python'),
    Q('scenario', 'A digit classifier is trained on centred images and fails on images shifted by two pixels. Which change addresses this most directly?',
      ['A larger learning rate', 'Training with randomly shifted copies of the images', 'Removing the pooling layers', 'Standardising each pixel separately'], 1,
      '''Augmentation shows the network the variation it must tolerate.''',
      ('d2l', 'Image augmentation')),
    Q('mcq', 'What problem did residual connections solve in very deep networks?',
      ['Overfitting on small datasets', 'Deeper plain networks reaching higher training error, because they were hard to optimise', 'Slow data loading', 'The need for labelled data'], 1,
      '''He and colleagues showed that the degradation was an optimisation problem, not overfitting.''',
      ('resnet-paper', 'The degradation problem')),
    Q('multiple-answer', '''When fine-tuning a pretrained network on a few hundred labelled images, which are sensible? (1) Replace the final
       layer to match the new classes (2) Freeze the early layers at first (3) Use a smaller learning rate for pretrained layers
       (4) Reinitialise all weights before training''',
      ['1, 2 and 3', '4 only', '1 and 4', 'All four'], 0,
      '''Reinitialising throws away exactly what transfer learning reuses.''',
      ('cs231n-transfer', 'Transfer learning: fine-tuning strategies')),
    Q('mcq', 'What does a 1 by 1 convolution do?',
      ['Nothing; it is the identity', 'Mixes channels at each position, changing their number cheaply', 'Blurs the image', 'Halves the spatial size'], 1,
      '''It is a dense layer applied across channels at every position.''',
      ('d2l', 'Multiple input and multiple output channels: 1 x 1 convolutional layer')),
    Q('scenario', 'A model must classify crop-disease photos from 300 labelled examples. What is the strongest starting point?',
      ['Train a deep CNN from random weights', 'Fine-tune a network pretrained on a large image dataset', 'Use a dense network on raw pixels', 'Collect no validation set to keep all data for training'], 1,
      '''Pretrained features transfer well to small datasets of natural images.''',
      ('cs231n-transfer', 'Transfer learning: fine-tuning strategies')),
    Q('mcq', 'Why does max pooling make a network more tolerant of small shifts?',
      ['It adds parameters', 'It keeps the strongest response in a window regardless of its exact position', 'It increases resolution', 'It normalises the inputs'], 1,
      '''A feature that moves within the window gives the same pooled value.''',
      ('dl-book', 'Section 9.3: pooling')),
])
