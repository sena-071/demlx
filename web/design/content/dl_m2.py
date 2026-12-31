"""Deep Learning, module 2: training deep networks. Lesson 4 runs in NumPy; lessons 5 and 6, in
dl_m2_torch.py, run in the DL environment (PyTorch on CPU), picked with DEMLX_PY_DL."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, F, FIG, EX, Q, lesson, quiz
from dl_m2_torch import L5, L6

M = ('dl-m2', 'Training Deep Networks')

OPTIMISERS = '''
import numpy as np

CURVATURE = np.array([1.0, 100.0])                   # f(w) = 0.5 * (w1**2 + 100 * w2**2)
loss = lambda w: 0.5 * np.sum(CURVATURE * w ** 2)
gradient = lambda w: CURVATURE * w
START = np.array([-4.0, 1.0])


def steps_to_converge(step, limit=2000, tol=1e-3):
    """Run an optimiser from START; return the steps needed to bring the loss below tol."""
    w, state = START.copy(), {}
    for t in range(1, limit + 1):
        w = step(w, gradient(w), state, t)
        if not np.isfinite(loss(w)) or loss(w) > 1e12:
            return "diverged"
        if loss(w) < tol:
            return t
    return f"not within {limit}"


def gd(lr):
    return lambda w, g, s, t: w - lr * g


def momentum(lr, beta=0.9):
    def step(w, g, s, t):
        s["v"] = beta * s.get("v", 0.0) + g          # a running sum of past gradients
        return w - lr * s["v"]
    return step


def rmsprop(lr, rho=0.9, eps=1e-8):
    def step(w, g, s, t):
        s["sq"] = rho * s.get("sq", 0.0) + (1 - rho) * g ** 2   # running mean of squared gradients
        return w - lr * g / (np.sqrt(s["sq"]) + eps)
    return step


def adam(lr, beta1=0.9, beta2=0.999, eps=1e-8):
    def step(w, g, s, t):
        s["m"] = beta1 * s.get("m", 0.0) + (1 - beta1) * g
        s["v"] = beta2 * s.get("v", 0.0) + (1 - beta2) * g ** 2
        m_hat, v_hat = s["m"] / (1 - beta1 ** t), s["v"] / (1 - beta2 ** t)   # bias correction
        return w - lr * m_hat / (np.sqrt(v_hat) + eps)
    return step
'''

L4 = lesson(
    'dl-l4', 'Optimisers: From Gradient Descent to Adam', 'dl-m2',
    objectives=[
        'Explain how the curvature of a loss surface limits gradient descent, using the condition number',
        'Derive and implement momentum, RMSProp and Adam, including Adam\'s bias correction',
        'Compare optimisers by measurement on the same problem, and read the comparison honestly',
        'Use learning-rate schedules with warm-up, and explain why AdamW decouples weight decay',
    ],
    prerequisites=['Lessons 1 to 3 of this course'],
    references=[
        ('dl-book', 'Chapter 8: optimization for training deep models'),
        ('adam-paper', 'Algorithm 1 and the bias correction'),
        ('adamw-paper', 'Decoupled weight decay regularization'),
        ('d2l', 'Optimization algorithms: momentum, RMSProp, Adam'),
        ('torch-optimization', 'Optimizers and the training loop'),
    ],
    blocks=[
        P('''Lesson 3 trained a network with plain gradient descent and found the learning rate delicate: a little too large and the
           loss exploded. Real loss surfaces make this worse. They contain long narrow valleys, where the slope is steep across
           and gentle along, plateaus where gradients are tiny, and saddle points where the surface curves up in some directions
           and down in others. Optimisers are refinements of gradient descent that cope with this terrain. This lesson builds
           the three that matter most, momentum, RMSProp and Adam, in NumPy on a problem small enough to understand completely,
           and measures what each buys.'''),
        H('Why narrow valleys are hard'),
        P('''Near a minimum, any smooth loss looks like a bowl, a quadratic. The test problem is the simplest bowl with a narrow
           valley: f(w) = 0.5 (w1 squared + 100 w2 squared). The curvature along w2 is 100 times the curvature along w1. That
           ratio of the largest to the smallest curvature is the condition number, kappa, here 100.'''),
        F(r'f(\mathbf{w}) = \tfrac{1}{2}\left(\lambda_1 w_1^2 + \lambda_2 w_2^2\right), \qquad \kappa = \frac{\lambda_{\max}}{\lambda_{\min}}',
          (r'\lambda_1, \lambda_2', 'the curvatures along each axis, 1 and 100: the eigenvalues of the Hessian'),
          (r'\kappa', 'the condition number, here 100')),
        P('''A gradient descent step multiplies the coordinate along each axis by 1 minus eta times its curvature. The step is
           stable only if every factor has absolute value below one, which requires eta below 2 divided by the largest curvature;
           and the slowest axis, the one with the smallest curvature, decides how many steps convergence takes. The best
           compromise gives a factor of (kappa - 1) / (kappa + 1) per step, painfully close to one when kappa is large.'''),
        F(r'w_i \leftarrow (1 - \eta\lambda_i)\, w_i, \qquad \text{stable iff } \eta < \frac{2}{\lambda_{\max}}, \qquad \text{best factor } \frac{\kappa - 1}{\kappa + 1}',
          (r'\eta', 'the learning rate'),
          (r'w_i', 'the coordinate along axis i')),
        CODE('python', OPTIMISERS + '''
print("gradient descent, eta = 2/101:", steps_to_converge(gd(2 / 101)))
print("gradient descent, eta = 0.021:", steps_to_converge(gd(0.021)))
''', result='''
            gradient descent, eta = 2/101: 275
            gradient descent, eta = 0.021: diverged
            ''', run=True, chain=True),
        P('''At the best learning rate, 2/101, gradient descent needs 275 steps to bring the loss below 0.001. A rate just five per
           cent higher, 0.021, exceeds 2/100 and diverges: the steep axis decides the largest safe step, and the flat axis then
           crawls. Networks have millions of directions with curvatures spread over many orders of magnitude, so this is the
           normal situation, not a contrived one.'''),
        H('Momentum'),
        P('''Momentum keeps a running sum of past gradients and steps along it. Across the valley, successive gradients point in
           opposite directions and cancel in the sum; along the valley, they agree and accumulate. The physical picture is a
           heavy ball rolling down the surface, damped by a friction factor beta.'''),
        F(r'\mathbf{v} \leftarrow \beta\,\mathbf{v} + \nabla f(\mathbf{w}), \qquad \mathbf{w} \leftarrow \mathbf{w} - \eta\,\mathbf{v}',
          (r'\mathbf{v}', 'the velocity: a decaying sum of past gradients'),
          (r'\beta', 'the momentum coefficient, often 0.9; it keeps a memory of about 1/(1 - beta) steps')),
        CODE('python', '''
print("momentum, eta = 0.01, beta = 0.9:   ", steps_to_converge(momentum(0.01, 0.9)))
print("momentum, eta = 0.033, beta = 0.669:", steps_to_converge(momentum(0.033, 0.669)))
''', result='''
            momentum, eta = 0.01, beta = 0.9:    94
            momentum, eta = 0.033, beta = 0.669: 37
            ''', run=True, chain=True),
        P('''With the common default beta of 0.9, momentum converges in about a third of the steps gradient descent needed. With
           settings tuned to this exact problem, which theory gives as eta = 4 / (sqrt(lambda_max) + sqrt(lambda_min)) squared and
           beta = ((sqrt(kappa) - 1) / (sqrt(kappa) + 1)) squared, it needs 37: its convergence depends on the square root of the
           condition number rather than on the condition number itself. Networks never reveal their curvatures, so the tuned
           values are a demonstration of what is possible, not a recipe.'''),
        H('Adaptive steps: RMSProp and Adam'),
        P('''Momentum still uses one learning rate for every parameter. RMSProp divides each parameter's gradient by a running
           root mean square of its recent gradients, so parameters with consistently large gradients take smaller steps and those
           with small gradients take larger ones. On the test problem, that equalises the two axes.'''),
        F(r's \leftarrow \rho\, s + (1 - \rho)\, g^2, \qquad w \leftarrow w - \eta\,\frac{g}{\sqrt{s} + \epsilon}',
          (r'g', 'the gradient for one parameter'),
          (r's', 'a running mean of its squared gradients'),
          (r'\rho', 'the decay of that mean, often 0.9 or 0.99'),
          (r'\epsilon', 'a tiny constant that prevents division by zero')),
        P('''Adam, introduced by Diederik Kingma and Jimmy Ba in 2015, combines the two ideas: a momentum-like running mean of the
           gradients, m, and an RMSProp-like running mean of their squares, v. Both start at zero, so in the first steps they
           are biased towards zero; Adam divides each by one minus its decay raised to the step number, which removes the bias.'''),
        F(r'm_t = \beta_1 m_{t-1} + (1-\beta_1) g_t, \quad v_t = \beta_2 v_{t-1} + (1-\beta_2) g_t^2, \quad \hat{m}_t = \frac{m_t}{1-\beta_1^t}, \quad \hat{v}_t = \frac{v_t}{1-\beta_2^t}, \quad w_t = w_{t-1} - \eta\,\frac{\hat{m}_t}{\sqrt{\hat{v}_t} + \epsilon}',
          (r'\beta_1, \beta_2', 'the decays of the two means, by default 0.9 and 0.999'),
          (r'\hat{m}_t, \hat{v}_t', 'the bias-corrected means'),
          (r't', 'the step number, starting at 1')),
        CODE('python', '''
print("RMSProp, eta = 0.1:", steps_to_converge(rmsprop(0.1)))
for lr in (0.1, 0.3, 1.0):
    print(f"Adam, eta = {lr}:", steps_to_converge(adam(lr)))
''', result='''
            RMSProp, eta = 0.1: 55
            Adam, eta = 0.1: 96
            Adam, eta = 0.3: 61
            Adam, eta = 1.0: 78
            ''', run=True, chain=True),
        P('''Both adaptive methods converge in 55 to 96 steps without any knowledge of the curvatures, and Adam does so across a
           tenfold range of learning rates. Because the update divides the gradient by its own typical size, Adam's step in each
           parameter is roughly eta regardless of how large the gradient is, so eta becomes a step length in the units of the
           parameters. That robustness, not raw speed, is why Adam became the default for most deep learning, and especially for
           the transformers of module 5.'''),
        P('''Read the comparison with care. On this one problem, tuned momentum beat both adaptive methods, and on many vision
           benchmarks, well-tuned stochastic gradient descent with momentum generalises as well as or better than Adam. A
           two-dimensional bowl cannot tell you which optimiser will win on a given network; it can tell you what each one does.'''),
        CODE('python', '''
import matplotlib.pyplot as plt


def path(step, n=60):
    w, state, points = START.copy(), {}, [START.copy()]
    for t in range(1, n + 1):
        w = step(w, gradient(w), state, t)
        points.append(w.copy())
    return np.array(points)


g1, g2 = np.meshgrid(np.linspace(-4.5, 1.0, 300), np.linspace(-1.2, 1.2, 300))
fig, ax = plt.subplots(figsize=(8, 4))
ax.contour(g1, g2, 0.5 * (g1 ** 2 + 100 * g2 ** 2), levels=[0.1, 1, 4, 10, 25, 50], colors="#D1D5DB", linewidths=1)
for name, step, color in [("gradient descent, eta = 2/101", gd(2 / 101), "#0072B2"),
                          ("momentum, eta = 0.01, beta = 0.9", momentum(0.01), "#D55E00"),
                          ("Adam, eta = 0.3", adam(0.3), "#009E73")]:
    points = path(step)
    ax.plot(points[:, 0], points[:, 1], marker="o", markersize=3, linewidth=1.2, color=color, label=name)
ax.plot(0, 0, marker="*", markersize=12, color="#1F2937")
ax.set(xlabel="w1 (gentle curvature)", ylabel="w2 (steep curvature)", title="The first 60 steps of three optimisers")
ax.legend(loc="lower right")
''', result='', run=True, chain=True, figure='dl-optimizer-paths'),
        FIG('dl-optimizer-paths', 'Elliptical contour lines of a narrow valley, wide along the horizontal w1 axis and narrow along w2, with the minimum marked by a star at the origin. Three paths start at the left at (-4, 1). The blue gradient-descent path zigzags sharply up and down across the valley while creeping right, and is still far from the star after 60 steps. The vermilion momentum path swings across the valley in wider arcs that shrink as it moves right, then circles the star in small loops. The green Adam path curves smoothly down and across towards the star without zigzagging, overshoots it to the right and loops back.',
            '''Gradient descent zigzags across the steep direction while crawling along the gentle one; momentum smooths the zigzag; Adam rescales each direction separately.'''),
        H('Why not use the curvature directly?'),
        P('''Newton's method divides the gradient by the curvature itself, the Hessian matrix of second derivatives, and on a
           quadratic bowl it jumps to the minimum in a single step whatever the condition number. Networks do not use it because
           the Hessian of a model with n parameters has n squared entries: for ten million parameters, a hundred trillion numbers,
           far too many to store, let alone invert, at every step. Its estimate from a mini-batch is also noisy, and near saddle
           points Newton's method is attracted to the saddle rather than repelled. The adaptive methods of this lesson can be read
           as cheap approximations: RMSProp and Adam estimate one curvature-like scale per parameter, a diagonal stand-in for the
           full matrix, at the cost of one extra number per parameter.'''),
        H('Saddle points, plateaus and noise'),
        P('''In two dimensions, the worry is local minima. In the millions of dimensions of a network, most points where the gradient
           vanishes are saddle points instead: the surface curves upwards in some directions and downwards in others, and for a
           point to be a minimum it must curve upwards in every one of them, which becomes improbable as dimensions multiply.
           Near a saddle, or on a wide plateau, gradients are tiny and plain gradient descent slows to a crawl. Momentum carries
           the optimiser through such regions on accumulated velocity, adaptive methods enlarge the small steps, and the noise of
           mini-batch gradients jostles the parameters off the flat ground. That noise is part of why stochastic training works as
           well as it does.'''),
        H('Batch size and gradient clipping'),
        P('''The mini-batch size sets how noisy each gradient estimate is. Larger batches give more accurate gradients and use
           hardware more efficiently, and can therefore take larger steps; a common heuristic raises the learning rate in proportion
           to the batch size, with a warm-up, up to a point beyond which larger batches stop helping. Smaller batches give noisier
           steps, which can help generalisation, at the cost of more steps per epoch.'''),
        P('''Occasionally a single batch produces an enormous gradient, for instance from an unusual example or a sharp cliff in the
           loss surface, and one step undoes hours of training. Gradient clipping rescales the whole gradient when its norm exceeds
           a threshold, keeping its direction but capping its length. Recurrent networks and transformers clip routinely, in
           PyTorch with torch.nn.utils.clip_grad_norm_ called between backward() and step().'''),
        F(r'\mathbf{g} \leftarrow \mathbf{g}\cdot\min\left(1, \frac{c}{\lVert \mathbf{g} \rVert}\right)',
          (r'\mathbf{g}', 'the gradient of all parameters, as one vector'),
          (r'c', 'the clipping threshold, often 1.0')),
        H('Learning-rate schedules'),
        P('''A constant learning rate is rarely best. Early in training, large steps make fast progress; later, they bounce around
           the minimum, and smaller steps settle into it. Schedules lower the rate over time. A cosine schedule falls smoothly from
           the base rate to near zero over training. Large networks, transformers above all, also start with a short linear
           warm-up from zero, because the adaptive statistics of Adam are unreliable in the first steps and a full-size step
           taken on them can destabilise training.'''),
        F(r'\eta_t = \eta_{\max}\cdot\frac{t}{T_w} \;\; (t < T_w), \qquad \eta_t = \frac{\eta_{\max}}{2}\left(1 + \cos\frac{\pi (t - T_w)}{T - T_w}\right) \;\; (t \ge T_w)',
          (r'\eta_{\max}', 'the base learning rate'),
          (r'T_w', 'the number of warm-up steps'),
          (r'T', 'the total number of steps')),
        CODE('python', '''
import math


def warmup_cosine(t, base=3e-4, warmup=50, total=1000):
    if t < warmup:
        return base * t / warmup
    return base / 2 * (1 + math.cos(math.pi * (t - warmup) / (total - warmup)))


for t in (0, 25, 50, 275, 525, 775, 1000):
    print(f"step {t:4d}: learning rate {warmup_cosine(t):.2e}")
''', result='''
            step    0: learning rate 0.00e+00
            step   25: learning rate 1.50e-04
            step   50: learning rate 3.00e-04
            step  275: learning rate 2.60e-04
            step  525: learning rate 1.50e-04
            step  775: learning rate 3.96e-05
            step 1000: learning rate 0.00e+00
            ''', run=True, chain=True),
        P('''The rate climbs linearly to its peak at step 50, is halved by step 525, half-way through the cosine, and reaches zero at
           the end. PyTorch provides such schedules in torch.optim.lr_scheduler; the important habit is to treat the schedule as
           part of the optimiser, choosing and reporting both together.'''),
        H('Weight decay and AdamW'),
        P('''Weight decay shrinks every weight a little at each step, which discourages large weights and acts as regularisation,
           as lesson 6 discusses. With plain gradient descent, adding an L2 penalty of lambda/2 times the squared weights
           to the loss and decaying the weights directly are the same thing. With Adam they are not: the penalty's gradient passes
           through Adam's division by the root mean square of the gradients, so weights with large gradients are barely decayed
           and weights with small gradients are decayed a lot. Ilya Loshchilov and Frank Hutter showed that applying the decay
           separately, outside the adaptive update, regularises better. That variant is AdamW, the standard optimiser for
           transformers.'''),
        F(r'\mathbf{w} \leftarrow \mathbf{w} - \eta\left(\frac{\hat{\mathbf{m}}}{\sqrt{\hat{\mathbf{v}}} + \epsilon} + \lambda\,\mathbf{w}\right)',
          (r'\lambda', 'the weight decay coefficient, applied to the weights directly'),
          (r'\hat{\mathbf{m}}, \hat{\mathbf{v}}', 'Adam\'s bias-corrected means, computed from the loss gradient alone')),
        H('Choosing in practice'),
        TABLE(['Optimiser', 'Typical use', 'Settings to start from'], [
            ['SGD with momentum', 'convolutional networks with a tuned schedule', 'momentum 0.9, learning rate tuned by factors of 3'],
            ['Adam', 'quick, robust default for most networks', 'learning rate 1e-3, betas 0.9 and 0.999'],
            ['AdamW', 'transformers and large models', 'learning rate 1e-4 to 1e-3, weight decay 0.01 to 0.1, warm-up and cosine'],
            ['RMSProp', 'some recurrent and reinforcement learning setups', 'learning rate 1e-3, rho 0.9'],
        ]),
        TIP('''Change one thing at a time. When a new optimiser or schedule seems to help, check it over more than one random seed:
           differences smaller than the spread between seeds are noise.'''),
        H('Common mistakes'),
        LIST(
            'Keeping a learning rate tuned for one optimiser after switching to another; Adam and SGD need very different rates.',
            'Using an L2 penalty in the loss with Adam and expecting the regularisation of AdamW.',
            'Skipping warm-up for large transformers, then seeing the loss explode in the first hundred steps.',
            'Declaring an optimiser better from a single run on a single seed.',
            'Forgetting that the schedule has to know the total number of steps, which changes with batch size and epochs.',
        ),
        EX('ex1', 'Momentum by hand',
           'Implement the momentum update and measure its convergence.',
           '''On the bowl f(w) = 0.5 (w1^2 + 25 w2^2), starting from (-4, 1), run momentum with eta = 0.03 and beta = 0.9: keep a
              velocity v, update it as beta * v + gradient, and step w by -eta * v. Print the first step number at which the loss
              falls below 0.001, and the loss at that step rounded to 5 decimals.''',
           solution='''
import numpy as np

curvature = np.array([1.0, 25.0])
w, v = np.array([-4.0, 1.0]), np.zeros(2)
for t in range(1, 501):
    g = curvature * w
    v = 0.9 * v + g
    w = w - 0.03 * v
    f = 0.5 * np.sum(curvature * w ** 2)
    if f < 1e-3:
        print(t, round(float(f), 5))
        break
''',
           expected='''
            66 0.00035
            ''',
           hint='The gradient of the bowl is curvature * w.',
           hints=['Update the velocity before the weights: v = 0.9 * v + g, then w = w - 0.03 * v.',
                  'Stop at the first t where the loss is below 1e-3.'],
           checks=['v = 0.9 * v + g', 'w = w - 0.03 * v'],
           starter='''
import numpy as np

curvature = np.array([1.0, 25.0])
w, v = np.array([-4.0, 1.0]), np.zeros(2)
''',
           explanation='''The velocity accumulates the consistent gradient along w1 and cancels the alternating one along w2, so the
              path stops zigzagging and converges in 66 steps.'''),
        EX('ex2', 'Why Adam corrects its bias',
           'Watch the bias correction at work in the first steps.',
           '''A parameter receives the same gradient, 2.0, at every step. For steps 1 to 3, update Adam's first moment
              m = 0.9 m + 0.1 g, starting from m = 0, and print on one line per step the step number, m rounded to 3 decimals and
              the corrected value m / (1 - 0.9^t) rounded to 3.''',
           solution='''
m = 0.0
for t in range(1, 4):
    m = 0.9 * m + 0.1 * 2.0
    print(t, round(m, 3), round(m / (1 - 0.9 ** t), 3))
''',
           expected='''
            1 0.2 2.0
            2 0.38 2.0
            3 0.542 2.0
            ''',
           hint='Divide m by 1 - 0.9 ** t, where t starts at 1.',
           hints=['The uncorrected mean starts far below the true gradient because m began at zero.'],
           checks=['m = 0.9 * m + 0.1 * 2.0', 'm / (1 - 0.9 ** t)'],
           starter='''
m = 0.0
''',
           explanation='''Uncorrected, the running mean reaches only a tenth of the true gradient after one step; the correction
              recovers the true value, 2.0, exactly, from the first step.'''),
        SUMMARY(
            'The condition number limits gradient descent: the steep direction caps the step, the gentle one sets the pace.',
            'Momentum accumulates consistent gradients and cancels oscillations; tuned, it depends on the square root of kappa.',
            'RMSProp and Adam scale each parameter\'s step by its gradient history; Adam corrects the bias of its zero start.',
            'Compare optimisers by measurement, over several seeds; robustness to the learning rate is Adam\'s main advantage.',
            'Use schedules with warm-up for large models, and AdamW for decoupled weight decay.',
        ),
    ])

LESSONS = [L4, L5, L6]

QUIZ = quiz('dl-m2-quiz', 'Module 2 quiz: training deep networks', 'dl-m2', difficulty='Advanced', minutes=12, questions=[
    Q('mcq', 'For f(w) = 0.5 (w1^2 + 100 w2^2), what is the largest stable learning rate for gradient descent?',
      ['1', 'Just under 2/100', '2', '0.5'], 1,
      '''Stability requires eta below 2 divided by the largest curvature, 100.''',
      ('dl-book', 'Section 8.2: ill-conditioning')),
    Q('scenario', 'Gradient descent zigzags across a narrow valley while creeping along it. Which change addresses that directly?',
      ['A larger learning rate', 'Momentum', 'Fewer epochs', 'A smaller batch'], 1,
      '''Momentum cancels the alternating component and accumulates the consistent one.''',
      ('d2l', 'Momentum')),
    Q('mcq', 'Why does Adam divide its moment estimates by 1 - beta^t?',
      ['To speed up late training', 'To remove the bias from starting the averages at zero', 'To add weight decay', 'To clip gradients'], 1,
      '''Without correction, early estimates are pulled towards zero.''',
      ('adam-paper', 'Initialization bias correction')),
    Q('mcq', 'What does AdamW change compared with Adam plus an L2 penalty in the loss?',
      ['It removes momentum', 'It applies weight decay directly to the weights, outside the adaptive scaling', 'It uses a larger learning rate', 'It removes bias correction'], 1,
      '''Decoupled decay shrinks all weights evenly.''',
      ('adamw-paper', 'Decoupling weight decay')),
    Q('code-output', 'Two backward passes run without zeroing gradients. What does w.grad hold?',
      ['tensor(3.)', 'tensor(6.)', 'tensor(0.)', 'An error'], 1,
      '''PyTorch accumulates gradients: 3 + 3.''',
      ('torch-autograd', 'Gradients accumulate'),
      code='''
        w = torch.tensor(1.0, requires_grad=True)
        for _ in range(2):
            (w * 3).backward()
        print(w.grad)
        ''', lang='python'),
    Q('scenario', 'Validation accuracy is unchanged when dropout is applied at evaluation time by mistake, but predictions vary from run to run. What was forgotten?',
      ['optimizer.step()', 'model.eval()', 'torch.manual_seed', 'loss.backward()'], 1,
      '''eval() switches dropout and batch normalisation to inference behaviour.''',
      ('torch-buildmodel', 'Training and evaluation modes')),
    Q('mcq', 'Why does He initialisation use a weight variance of 2 / fan_in for ReLU layers?',
      ['ReLU doubles its input', 'ReLU zeroes about half its inputs, halving the signal variance', 'To make weights positive', 'To speed up the GPU'], 1,
      '''The factor 2 compensates for the half of the inputs ReLU sets to zero.''',
      ('he-2015', 'Forward propagation case')),
    Q('true-false', 'True or false: batch normalisation uses the statistics of the current batch at training time and running averages at evaluation time.',
      ['True', 'False'], 0,
      '''Running averages make evaluation independent of batch composition.''',
      ('batchnorm-paper', 'Inference with batch-normalized networks')),
    Q('scenario', 'A 10-class classifier starts training with a loss of 9.0. What does that suggest?',
      ['Everything is normal', 'Initialisation or input scaling is off; an untrained model should score about ln 10 = 2.3', 'The learning rate is too low', 'The dataset is too large'], 1,
      '''Uniform predictions over 10 classes give a cross-entropy of ln 10.''',
      ('cs231n-nn3', 'Sanity checks: look for correct loss at chance performance')),
    Q('multiple-answer', '''Which help a large network trained on 200 examples generalise? (1) Early stopping on validation loss
       (2) Weight decay (3) Dropout (4) Training longer after the training loss reaches zero''',
      ['1, 2 and 3', '4 only', '1 and 4', 'All four'], 0,
      '''Training on after memorisation only increases overconfidence.''',
      ('dl-book', 'Chapter 7: regularization')),
    Q('mcq', 'What is the purpose of a learning-rate warm-up?',
      ['To save memory', 'To avoid destabilising early steps taken on unreliable statistics', 'To end training sooner', 'To replace weight decay'], 1,
      '''Adaptive statistics are noisy in the first steps.''',
      ('d2l', 'Learning rate scheduling: warmup')),
    Q('mcq', 'What makes a PyTorch training run reproducible on the same machine?',
      ['Large batches', 'Seeding torch and the data loader\'s generator, and avoiding non-deterministic operations', 'Using Adam', 'Calling model.eval()'], 1,
      '''Every source of randomness must be seeded.''',
      ('torch-reproducibility', 'Controlling sources of randomness')),
])
