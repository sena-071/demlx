"""Mathematics for Machine Learning, module 2: derivatives, gradients and gradient descent."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('mth-m2', 'Derivatives and Optimisation')

L4 = lesson(
    'mth-l4', 'Derivatives: Rates of Change', 'mth-m2',
    objectives=[
        'Explain a derivative as the slope of a curve at a point and as a rate of change',
        'Approximate a derivative numerically with forward and central differences',
        'Differentiate simple functions with the power, sum and constant-multiple rules',
        'Use a zero derivative to find a minimum, and show that the mean minimises squared error',
    ],
    prerequisites=[
        'Module 1 of this course: notation and functions',
        'School algebra: powers and the equation of a straight line',
    ],
    references=[
        ('mml-book', 'Chapter 5, Vector Calculus: differentiation of univariate functions'),
        ('d2l', 'Section 2.4, Calculus'),
        ('dl-book', 'Section 4.3, Gradient-based optimization'),
    ],
    blocks=[
        P('''Training a machine learning model means adjusting its parameters to make a loss smaller. To do that well
           you need to know, for each parameter, which way to move it and how strongly the loss responds. That
           information is exactly what a derivative gives. This lesson builds the idea of a derivative from the slope
           of a straight line, computes derivatives numerically so you can check any formula, introduces the few rules
           you need to differentiate by hand, and ends with a result every data scientist uses without noticing: the
           mean is the single number that minimises squared error.'''),
        H('From the slope of a line to the slope of a curve'),
        P('''The slope of a straight line is rise over run: how much the output changes for each unit of input. A taxi
           fare of 50 ouguiya plus 20 per kilometre has slope 20, the same everywhere. A curve has a different slope at
           each point. Zoom in far enough on any smooth curve and it looks like a straight line; the slope of that
           line is the derivative at that point. It tells you how fast the output is changing there, and in which
           direction.'''),
        P('''To compute it, take two points close together, x and x + h, and measure rise over run between them.
           As h shrinks towards zero, this ratio settles on the derivative.'''),
        F(r"f'(x) = \lim_{h \to 0} \frac{f(x+h) - f(x)}{h}",
          ("f'(x)", 'the derivative of f at x, read "f prime of x"'),
          ('h', 'a small step in the input'),
          (r'\lim_{h \to 0}', 'the value the ratio approaches as h shrinks to zero')),
        CODE('python', '''
            import numpy as np

            def f(x):
                return x ** 2 - 4 * x + 5

            for h in [0.1, 0.01, 0.001]:
                forward = (f(3 + h) - f(3)) / h
                central = (f(3 + h) - f(3 - h)) / (2 * h)
                print(f"h={h}: forward {forward:.4f}, central {central:.4f}")
            ''', result='''
            h=0.1: forward 2.1000, central 2.0000
            h=0.01: forward 2.0100, central 2.0000
            h=0.001: forward 2.0010, central 2.0000
            ''', run=True, chain=True),
        P('''The forward difference approaches 2 as h shrinks; the central difference, which looks equally far on
           both sides, is exactly 2 for this function and is far more accurate in general. Numerical derivatives are
           how you check a derivative you worked out by hand, and deep learning libraries use the same idea, called
           gradient checking, to test their implementations. Do not make h too small, though: around 1e-8 and below,
           floating-point rounding errors swamp the result.'''),
        H('Rules for differentiating by hand'),
        P('''For the functions in this course, a few rules are enough. They follow from the definition above, and
           each can be checked numerically.'''),
        TABLE(['Function', 'Derivative', 'Example'], [
            ['a constant c', '0', 'the derivative of 5 is 0'],
            ['x to the power n', 'n times x to the power n - 1', 'x squared becomes 2x; x cubed becomes 3x squared'],
            ['c times f(x)', 'c times f\'(x)', '4x becomes 4'],
            ['f(x) + g(x)', 'f\'(x) + g\'(x)', 'x squared - 4x + 5 becomes 2x - 4'],
            ['e to the power x', 'e to the power x', 'the exponential is its own derivative'],
            ['ln x', '1 / x', 'the derivative of ln x at x = 4 is 0.25'],
        ]),
        P('''Applying the rules to f(x) = x squared - 4x + 5 term by term gives f'(x) = 2x - 4. At x = 3 that is 2,
           matching the numerical result. At x = 2 it is 0, and at x = 1 it is -2, so the curve falls to the left of
           2 and rises to the right of it.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            xs = np.linspace(-0.5, 4.5, 200)
            fig, ax = plt.subplots()
            ax.plot(xs, f(xs), label="f(x) = x² - 4x + 5")
            for x0, color in [(3, "#D55E00"), (2, "#009E73")]:
                slope = 2 * x0 - 4
                t = np.array([x0 - 1.2, x0 + 1.2])
                ax.plot(t, f(x0) + slope * (t - x0), color=color, linestyle="--",
                        label=f"tangent at x = {x0}, slope {slope}")
                ax.plot([x0], [f(x0)], "o", color=color)
            ax.set_xlabel("x")
            ax.set_ylabel("f(x)")
            ax.set_ylim(0, 8)
            ax.legend(loc="upper center")
            ''', result='', run=True, chain=True, figure='mth-tangent'),
        FIG('mth-tangent', 'A U-shaped curve, f(x) = x squared - 4x + 5, with its lowest point at x = 2. A dashed tangent line touches the curve at x = 3 and rises with slope 2. A second, horizontal dashed tangent line touches the bottom of the curve at x = 2, with slope 0.',
            '''The derivative is the slope of the tangent line. At x = 3 the curve rises with slope 2; at its lowest
               point, x = 2, the tangent is flat and the derivative is 0.'''),
        H('A zero derivative marks a minimum or a maximum'),
        P('''At the bottom of a valley the curve is momentarily flat, so its derivative is zero. Setting the derivative
           to zero and solving is therefore the classic way to find a minimum: 2x - 4 = 0 gives x = 2, and f(2) = 1.
           A zero derivative can also mark a maximum, the top of a hill, or a flat point that is neither. The sign of
           the derivative on either side tells them apart: falling then rising means a minimum. The second
           derivative, the derivative of the derivative, measures curvature; a positive value means the curve bends
           upwards, like a valley.'''),
        H('Why the mean minimises squared error'),
        P('''Suppose you must predict every value in a dataset with one number c, and you are judged by the sum of
           squared errors. Which c is best? Differentiate the loss with respect to c and set the result to zero.'''),
        F(r'L(c) = \sum_{i=1}^{n} (y_i - c)^2, \qquad L\'(c) = -2\sum_{i=1}^{n} (y_i - c) = 0 \;\Longrightarrow\; c = \bar{y}',
          ('L(c)', 'the sum of squared errors when every prediction is c'),
          ("L'(c)", 'its derivative with respect to c'),
          (r'\bar{y}', 'the mean of the y values')),
        CODE('python', '''
            y = np.array([3.0, 7.0, 8.0, 10.0, 12.0])
            cs = np.linspace(0, 15, 1501)
            squared = [np.sum((y - c) ** 2) for c in cs]
            absolute = [np.sum(np.abs(y - c)) for c in cs]
            print(f"best c for squared error {cs[np.argmin(squared)]:.1f}, mean {y.mean():.1f}")
            print(f"best c for absolute error {cs[np.argmin(absolute)]:.1f}, median {np.median(y):.1f}")
            ''', result='''
            best c for squared error 8.0, mean 8.0
            best c for absolute error 8.0, median 8.0
            ''', run=True, chain=True),
        P('''A grid search confirms the calculus: the mean minimises squared error. The same search with absolute
           error finds the median, which happens to equal the mean for this small dataset but not in general. This is
           why a regression model trained with squared error predicts a conditional mean, while one trained with
           absolute error predicts a conditional median, which is less sensitive to outliers. The choice of loss
           decides what a model estimates.'''),
        H('Derivatives in machine learning'),
        LIST(
            'A loss function measures how wrong a model is; its derivative with respect to a parameter says how the loss responds when that parameter moves.',
            'A positive derivative means increasing the parameter increases the loss, so the parameter should decrease, and the reverse.',
            'The size of the derivative says how sensitive the loss is to that parameter at the current point.',
            'Models with many parameters need many derivatives at once: the gradient of lesson 5.',
        ),
        H('Common mistakes'),
        LIST(
            'Using a forward difference when a central difference is far more accurate.',
            'Choosing h so small that rounding errors dominate the numerical derivative.',
            'Assuming every zero derivative is a minimum; check the sign on either side or the curvature.',
            'Forgetting that the absolute value has no derivative at zero, which is why absolute-error losses need special handling.',
        ),
        EX('ex1', 'A numerical derivative',
           'Write a central-difference function and test it on three functions.',
           '''Write derivative(f, x, h=1e-5) returning (f(x + h) - f(x - h)) / (2 * h). Print, with four decimals and
              separated by spaces, the derivative of x cubed at 2, of np.exp at 0 and of np.log at 4.''',
           solution='''
            import numpy as np

            def derivative(f, x, h=1e-5):
                return (f(x + h) - f(x - h)) / (2 * h)

            print(f"{derivative(lambda x: x ** 3, 2.0):.4f} {derivative(np.exp, 0.0):.4f} {derivative(np.log, 4.0):.4f}")
            ''',
           expected='''
            12.0000 1.0000 0.2500
            ''',
           hint='A lambda gives a quick one-line function: lambda x: x ** 3.',
           hints=['By the rules, the answers should be 3 × 2 squared = 12, e to the power 0 = 1 and 1 / 4.'],
           checks=['(2 * h)', 'derivative(np.exp'],
           starter='''
            import numpy as np

            def derivative(f, x, h=1e-5):
                ...
            ''',
           explanation='''The numerical results match the rules to four decimals. Keep this function: it checks any
              derivative you derive by hand.'''),
        EX('ex2', 'The slope of a loss',
           'Evaluate the derivative of squared error at two points.',
           '''For y = [3, 7, 8, 10, 12], the derivative of the sum of squared errors with respect to a constant
              prediction c is -2 * sum(y - c). Print it at c = 5 and at c = the mean of y, with two decimals, in the
              format shown. Add 0.0 to the second value so that a negative zero prints as 0.00.''',
           solution='''
            import numpy as np

            y = np.array([3.0, 7.0, 8.0, 10.0, 12.0])
            slope = lambda c: -2 * np.sum(y - c)
            print(f"slope at 5: {slope(5.0):.2f}, slope at {y.mean():.0f}: {slope(y.mean()) + 0.0:.2f}")
            ''',
           expected='''
            slope at 5: -30.00, slope at 8: 0.00
            ''',
           hint='np.sum(y - c) adds the residuals.',
           hints=['A negative slope at c = 5 means the loss falls as c increases, so the best c is larger than 5.'],
           checks=['np.sum(y - c)', 'y.mean()'],
           starter='''
            import numpy as np

            y = np.array([3.0, 7.0, 8.0, 10.0, 12.0])
            ''',
           explanation='''At c = 5 the slope is -30: raising c would lower the loss. At the mean, 8, the slope is zero,
              the minimum. Gradient descent, in lesson 6, follows exactly this signal.'''),
        SUMMARY(
            'A derivative is the slope of a curve at a point: how fast the output changes with the input.',
            'Central differences approximate derivatives accurately and check hand-derived formulas.',
            'The power, sum and constant-multiple rules cover the functions in this course.',
            'Setting a derivative to zero finds minima and maxima; check which one you found.',
            'The mean minimises squared error and the median minimises absolute error: the loss decides what a model estimates.',
        ),
    ])

L5 = lesson(
    'mth-l5', 'Partial Derivatives, Gradients and the Chain Rule', 'mth-m2',
    objectives=[
        'Compute partial derivatives of a function of several variables by holding the others fixed',
        'Assemble partial derivatives into a gradient and explain why it points uphill',
        'Apply the chain rule to composed functions such as the sigmoid of a linear model',
        'Check an analytic gradient against a numerical one',
    ],
    prerequisites=[
        'Lesson 4 of this course: derivatives',
        'Module 1 of this course: vectors and matrix products',
    ],
    references=[
        ('mml-book', 'Sections 5.2 and 5.3, Partial differentiation and gradients'),
        ('d2l', 'Section 2.4, Calculus: partial derivatives, gradients and the chain rule'),
        ('torch-autograd', 'A gentle introduction to torch.autograd'),
        ('nielsen-nndl', 'Chapter 2, How the backpropagation algorithm works'),
    ],
    blocks=[
        P('''A real model has many parameters: a linear regression on ten features has eleven, a small neural network
           has thousands. Its loss is a function of all of them at once. This lesson extends the derivative to such
           functions. A partial derivative measures the effect of one parameter while the others stay still; the
           gradient collects all of them into one vector that points in the direction of steepest increase. The chain
           rule then shows how to differentiate functions built from other functions, which is all a neural network
           is, and it is the mathematical heart of backpropagation.'''),
        H('Partial derivatives'),
        P('''Picture a landscape whose height depends on two coordinates, east and north. Standing at one point, you
           can ask how steeply the ground rises if you walk due east, and separately how steeply if you walk due
           north. Each of those is a partial derivative. To compute one, treat every other variable as a constant and
           differentiate as in lesson 4. The curly d in the notation signals a partial derivative.'''),
        F(r'g(w_1, w_2) = (w_1 - 1)^2 + 3(w_2 + 2)^2, \qquad \frac{\partial g}{\partial w_1} = 2(w_1 - 1), \quad \frac{\partial g}{\partial w_2} = 6(w_2 + 2)',
          (r'\frac{\partial g}{\partial w_1}', 'the partial derivative of g with respect to w_1, holding w_2 fixed'),
          (r'\frac{\partial g}{\partial w_2}', 'the partial derivative with respect to w_2, holding w_1 fixed')),
        H('The gradient'),
        P('''The gradient is the vector of all partial derivatives, written with the nabla symbol. At any point it
           points in the direction in which the function increases fastest, and its length says how steep that
           direction is. Its negative therefore points downhill as steeply as possible, which is the direction an
           optimiser wants. At a minimum, every partial derivative is zero, so the gradient is the zero vector.'''),
        F(r'\nabla g(w) = \left(\frac{\partial g}{\partial w_1}, \frac{\partial g}{\partial w_2}\right)',
          (r'\nabla g(w)', 'the gradient of g at the point w, a vector with one entry per parameter')),
        CODE('python', '''
            import numpy as np

            def g(w):
                return (w[0] - 1) ** 2 + 3 * (w[1] + 2) ** 2

            def numerical_gradient(fun, w, h=1e-6):
                grad = np.zeros_like(w)
                for i in range(len(w)):
                    step = np.zeros_like(w)
                    step[i] = h                       # move one coordinate, hold the others fixed
                    grad[i] = (fun(w + step) - fun(w - step)) / (2 * h)
                return grad

            w = np.array([3.0, 1.0])
            print(np.round(numerical_gradient(g, w), 4), np.array([2 * (w[0] - 1), 6 * (w[1] + 2)]))
            print(np.round(numerical_gradient(g, np.array([1.0, -2.0])), 4) + 0.0)   # + 0.0 turns -0.0 into 0.0
            ''', result='''
            [ 4. 18.] [ 4. 18.]
            [0. 0.]
            ''', run=True, chain=True),
        P('''At (3, 1) the gradient is (4, 18): the function rises much faster in the w_2 direction, because of the
           factor 3 in front of its term. At (1, -2), the minimum, the gradient is zero in both coordinates. The
           numerical gradient function moves one coordinate at a time, which is exactly the definition of a partial
           derivative turned into code. It needs two function evaluations per parameter, which is fine for checking
           but far too slow for training a model with millions of parameters.'''),
        H('Why the gradient is the steepest direction'),
        P('''The slope of a function in any direction u, where u is a vector of length 1, is the dot product of the
           gradient with u. From lesson 2 of module 1, a dot product equals the product of the two lengths and the
           cosine of the angle between them. With u of length 1, the slope is therefore the length of the gradient
           times the cosine of the angle between u and the gradient. The cosine is largest, 1, when u points exactly
           along the gradient, so that is the direction of steepest ascent; it is -1 in the opposite direction, the
           steepest descent; and it is 0 at right angles, along a contour line, where the function does not change at
           all.'''),
        H('The gradient has the shape of the parameters'),
        P('''In code, the gradient of a loss with respect to a vector of d weights is a vector of d numbers, and with
           respect to a weight matrix of shape (m, n) it is a matrix of shape (m, n): one partial derivative for every
           parameter. PyTorch stores it in the .grad attribute next to each parameter for exactly this reason. Checking
           that a gradient has the same shape as the parameters it belongs to is a quick test that catches many bugs
           in hand-written training code.'''),
        H('The chain rule'),
        P('''Many functions are built by feeding one function into another. Logistic regression computes a weighted
           sum z, then squeezes it into a probability with the sigmoid function, then measures the error with a loss.
           The chain rule says how to differentiate such a chain: multiply the derivatives of the links. If y depends
           on u and u depends on x, a small change in x changes u at rate du/dx, and each unit change in u changes y
           at rate dy/du, so the overall rate is their product.'''),
        F(r'\frac{dy}{dx} = \frac{dy}{du}\cdot\frac{du}{dx}',
          ('u', 'the intermediate quantity: the output of the inner function'),
          (r'\frac{dy}{du}, \frac{du}{dx}', 'the derivatives of the outer and the inner function')),
        P('''For example, (3x + 1) squared is the square of u = 3x + 1. The outer derivative is 2u, the inner one is 3,
           so the derivative is 2(3x + 1) times 3, which is 42 at x = 2. The sigmoid, 1 / (1 + e to the power -z), has a
           famously tidy derivative: the sigmoid times one minus the sigmoid.'''),
        CODE('python', '''
            def sigmoid(z):
                return 1 / (1 + np.exp(-z))

            z = 0.5
            analytic = sigmoid(z) * (1 - sigmoid(z))
            numeric = (sigmoid(z + 1e-6) - sigmoid(z - 1e-6)) / 2e-6
            print(f"sigmoid derivative: analytic {analytic:.6f}, numeric {numeric:.6f}")
            ''', result='''
            sigmoid derivative: analytic 0.235004, numeric 0.235004
            ''', run=True, chain=True),
        H('The gradient of logistic regression'),
        P('''Chaining three links, the log loss of a prediction, the sigmoid and the weighted sum, gives the gradient
           of logistic regression's loss with respect to its weights. After the algebra, almost everything cancels
           and the result is remarkably simple: the features weighted by the prediction errors, averaged over the
           examples.'''),
        F(r'\nabla_w \mathcal{L} = \frac{1}{n} X^{\top}\big(\sigma(Xw) - y\big)',
          ('X', 'the data matrix, one row per example'),
          (r'\sigma(Xw)', 'the predicted probabilities'),
          ('y', 'the true labels, 0 or 1'),
          (r'\mathcal{L}', 'the average log loss')),
        CODE('python', '''
            X = np.array([[1.0, 2.0], [1.0, -1.0], [1.0, 0.5]])
            y = np.array([1.0, 0.0, 1.0])
            w = np.array([0.1, 0.3])

            def log_loss(w):
                p = sigmoid(X @ w)
                return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))

            analytic = X.T @ (sigmoid(X @ w) - y) / len(y)
            print(np.round(analytic, 6), np.round(numerical_gradient(log_loss, w), 6))
            ''', result='''
            [-0.10649  -0.444234] [-0.10649  -0.444234]
            ''', run=True, chain=True),
        P('''The formula and the numerical gradient agree to six decimals. This comparison, a gradient check, is the
           standard way to test a hand-written gradient. The matrix form computes the gradient for every weight at
           once with one matrix product, which is how libraries make it fast.'''),
        H('Backpropagation and automatic differentiation'),
        P('''A neural network is a long chain of simple functions: matrix products, additions and non-linear functions,
           layer after layer. Backpropagation is the chain rule applied systematically from the loss back to the
           first layer, reusing each intermediate result so that the whole gradient costs only about as much as one
           extra pass through the network. Libraries such as PyTorch do this automatically: they record every
           operation as it runs and then apply the chain rule backwards. You will use that in the Deep Learning
           course; knowing the chain rule means you know what it computes and can recognise when a gradient is
           wrong.'''),
        H('Common mistakes'),
        LIST(
            'Forgetting to hold the other variables fixed when taking a partial derivative.',
            'Moving in the direction of the gradient when minimising; the gradient points uphill.',
            'Dropping the inner derivative in the chain rule, for example writing 2(3x + 1) instead of 2(3x + 1) × 3.',
            'Trusting a hand-written gradient without a numerical check.',
        ),
        EX('ex1', 'A numerical gradient',
           'Compute both partial derivatives of a two-variable function.',
           '''For h(w) = w_1 squared times w_2 + 3 w_2 (in code, w[0] ** 2 * w[1] + 3 * w[1]), compute the gradient at
              (2, 1) with central differences, one coordinate at a time, and print it rounded to four decimals.''',
           solution='''
            import numpy as np

            def h(w):
                return w[0] ** 2 * w[1] + 3 * w[1]

            def numerical_gradient(fun, w, eps=1e-6):
                grad = np.zeros_like(w)
                for i in range(len(w)):
                    step = np.zeros_like(w)
                    step[i] = eps
                    grad[i] = (fun(w + step) - fun(w - step)) / (2 * eps)
                return grad

            print(np.round(numerical_gradient(h, np.array([2.0, 1.0])), 4))
            ''',
           expected='''
            [4. 7.]
            ''',
           hint='Build a step vector of zeros with eps in position i.',
           hints=['By hand: the partial derivative with respect to w_1 is 2 w_1 w_2 = 4, and with respect to w_2 is w_1 squared + 3 = 7.'],
           checks=['np.zeros_like(w)', '(2 * eps)'],
           starter='''
            import numpy as np

            def h(w):
                return w[0] ** 2 * w[1] + 3 * w[1]
            ''',
           explanation='''Holding w_2 fixed, w_1 squared times w_2 differentiates to 2 w_1 w_2; holding w_1 fixed, the
              whole function is linear in w_2 with slope w_1 squared + 3. The numerical result confirms both.'''),
        EX('ex2', 'The chain rule',
           'Differentiate a composed function by hand and check it.',
           '''For f(x) = (3x + 1) squared, print the derivative at x = 2 computed with the chain rule,
              2(3x + 1) × 3, and the central-difference estimate with h = 1e-6, both with four decimals.''',
           solution='''
            f = lambda x: (3 * x + 1) ** 2
            analytic = 2 * (3 * 2 + 1) * 3
            numeric = (f(2 + 1e-6) - f(2 - 1e-6)) / 2e-6
            print(f"analytic {analytic:.4f}, numeric {numeric:.4f}")
            ''',
           expected='''
            analytic 42.0000, numeric 42.0000
            ''',
           hint='The outer function is u squared, with derivative 2u; the inner function is 3x + 1, with derivative 3.',
           hints=['2e-6 in the denominator is 2 times h.'],
           checks=['2 * (3 * 2 + 1) * 3', '2e-6'],
           starter='''
            f = lambda x: (3 * x + 1) ** 2
            ''',
           explanation='''Multiplying the outer derivative, 2 × 7 = 14, by the inner one, 3, gives 42. Forgetting the
              inner factor would give 14, and the numerical check would catch it.'''),
        SUMMARY(
            'A partial derivative changes one variable while holding the others fixed.',
            'The gradient collects all partial derivatives; it points uphill, and its negative points downhill.',
            'The chain rule multiplies the derivatives of the links in a chain of functions.',
            'Logistic regression\'s gradient is X transpose times the prediction errors, divided by n.',
            'Backpropagation is the chain rule applied systematically; always check hand-written gradients numerically.',
        ),
    ])

L6 = lesson(
    'mth-l6', 'Gradient Descent', 'mth-m2',
    objectives=[
        'Describe the gradient descent update and implement it for one and several parameters',
        'Choose a learning rate and recognise the signs of one that is too small or too large',
        'Fit a linear regression by gradient descent and check it against the exact solution',
        'Explain why feature scaling speeds up gradient descent and what stochastic and mini-batch variants change',
    ],
    prerequisites=[
        'Lesson 5 of this course: gradients',
        'Lesson 3 of this course: least squares',
    ],
    references=[
        ('d2l', 'Chapter 12, Optimization Algorithms: gradient descent and SGD'),
        ('dl-book', 'Section 4.3, Gradient-based optimization'),
        ('google-mlcc', 'Linear regression: gradient descent and learning rate'),
        ('scipy-optimize', 'scipy.optimize.minimize'),
    ],
    blocks=[
        P('''The previous lessons gave you the ingredients: a loss to minimise and its gradient, which points uphill.
           Gradient descent combines them into the algorithm that trains almost every modern model, from linear
           regression to large language models. Start somewhere, compute the gradient, take a small step against it,
           and repeat. This lesson implements it from scratch, shows what the learning rate does, fits a linear
           regression with it, and explains why scaling features matters so much in practice.'''),
        H('The update rule'),
        P('''Imagine walking down a hillside in fog. You cannot see the valley, but you can feel the slope under your
           feet. A sensible strategy is to step in the steepest downhill direction, check the slope again and repeat.
           The size of each step matters: tiny steps waste time, while huge steps can carry you across the valley
           and up the other side.'''),
        F(r'w_{t+1} = w_t - \eta\, \nabla \mathcal{L}(w_t)',
          ('w_t', 'the parameters after t steps'),
          (r'\eta', 'the learning rate: how far to move against the gradient'),
          (r'\nabla \mathcal{L}(w_t)', 'the gradient of the loss at the current parameters')),
        CODE('python', '''
            import numpy as np

            def f(x):
                return x ** 2 - 4 * x + 5            # minimum at x = 2, f(2) = 1

            x, lr = 0.0, 0.1
            for step in range(1, 31):
                grad = 2 * x - 4
                x = x - lr * grad
                if step in (1, 2, 5, 10, 20, 30):
                    print(f"step {step:>2}: x = {x:.4f}, f(x) = {f(x):.4f}")
            ''', result='''
            step  1: x = 0.4000, f(x) = 3.5600
            step  2: x = 0.7200, f(x) = 2.6384
            step  5: x = 1.3446, f(x) = 1.4295
            step 10: x = 1.7853, f(x) = 1.0461
            step 20: x = 1.9769, f(x) = 1.0005
            step 30: x = 1.9975, f(x) = 1.0000
            ''', run=True, chain=True),
        P('''From x = 0, where the slope is -4, the first step moves right by 0.4. Each step is smaller than the last,
           because the slope flattens near the minimum, so the algorithm slows down naturally as it approaches x = 2.
           After 30 steps it is within 0.003 of the answer.'''),
        H('The learning rate'),
        CODE('python', '''
            for lr in [0.01, 0.1, 0.9, 1.1]:
                x = 0.0
                for _ in range(20):
                    x = x - lr * (2 * x - 4)
                print(f"learning rate {lr}: x after 20 steps = {x:.4f}")
            ''', result='''
            learning rate 0.01: x after 20 steps = 0.6648
            learning rate 0.1: x after 20 steps = 1.9769
            learning rate 0.9: x after 20 steps = 1.9769
            learning rate 1.1: x after 20 steps = -74.6752
            ''', run=True, chain=True),
        LIST(
            'Too small (0.01): progress is steady but slow; after 20 steps x has covered only a third of the way.',
            'Well chosen (0.1): fast, smooth convergence.',
            'Large (0.9): each step overshoots the minimum and lands on the other side, but a little closer, so it zigzags in. Here it happens to match 0.1 exactly after 20 steps.',
            'Too large (1.1): each overshoot is bigger than the last and x flies off to -74.7. The loss grows instead of shrinking: the run has diverged.',
        ),
        P('''For this function, the distance to the minimum is multiplied by 1 - 2 × lr at each step. With lr = 0.1 the
           factor is 0.8; with 0.9 it is -0.8, the same size with alternating sign, which explains the identical
           result; with 1.1 it is -1.2, larger than 1 in size, so the error grows. Real losses are not this simple,
           but the lesson carries over: if the loss rises or turns into nan, lower the learning rate; if it falls
           painfully slowly, raise it.'''),
        H('Several parameters'),
        P('''With several parameters, the update is the same formula applied to a vector. The plot below runs gradient
           descent on g(w) = (w_1 - 1) squared + 3(w_2 + 2) squared from lesson 5, starting at (-2, 1), with two
           learning rates.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            def grad_g(w):
                return np.array([2 * (w[0] - 1), 6 * (w[1] + 2)])

            w1s, w2s = np.meshgrid(np.linspace(-3, 3, 200), np.linspace(-4, 2, 200))
            G = (w1s - 1) ** 2 + 3 * (w2s + 2) ** 2
            fig, ax = plt.subplots(figsize=(6, 5.5))
            ax.contour(w1s, w2s, G, levels=[0.5, 2, 5, 10, 20, 35], colors="#9CA3AF", linewidths=1)
            for lr, color in [(0.1, "#0072B2"), (0.3, "#D55E00")]:
                w = np.array([-2.0, 1.0])
                path = [w]
                for _ in range(30):
                    w = w - lr * grad_g(w)
                    path.append(w)
                path = np.array(path)
                ax.plot(path[:, 0], path[:, 1], "o-", color=color, markersize=4, linewidth=1.5,
                        label=f"learning rate {lr}")
                print(f"learning rate {lr}: end at {np.round(w, 3)}")
            ax.plot([1], [-2], marker="*", color="#1F2937", markersize=14, linestyle="none")
            ax.set_xlabel("w1")
            ax.set_ylabel("w2")
            ax.set_aspect("equal")
            ax.legend(loc="lower right")
            ''', result='''
            learning rate 0.1: end at [ 0.996 -2.   ]
            learning rate 0.3: end at [ 1.    -1.996]
            ''', run=True, chain=True, figure='mth-gd-path'),
        FIG('mth-gd-path', 'Elliptical contour lines of a bowl-shaped function, stretched horizontally, with the minimum marked by a star at (1, -2). A blue path with learning rate 0.1 curves smoothly from the start at (-2, 1) down to the star. An orange path with learning rate 0.3 jumps far below and above the minimum in the w2 direction, zigzagging up and down before settling on the star.',
            '''Gradient descent on an elongated bowl. With learning rate 0.1 the path curves smoothly to the minimum.
               With 0.3 it moves quickly along the shallow direction, w1, but overshoots in the steep direction, w2,
               and zigzags across the bowl before settling.'''),
        P('''Both runs reach the minimum, but by different routes. The bowl is three times steeper in w_2 than in w_1,
           so a learning rate large enough to make quick progress in the shallow direction overshoots in the steep
           one. Above 1/3, the steep direction diverges altogether. This mismatch of steepness between directions is
           the main practical difficulty of gradient descent, and it leads directly to feature scaling.'''),
        H('Fitting a linear regression'),
        P('''For linear regression with mean squared error, the gradient with respect to the intercept is twice the
           mean error, and with respect to the slope it is twice the mean of the error times x. Gradient descent on
           those gradients should reach the same answer as the exact least-squares solution from lesson 3.'''),
        CODE('python', '''
            rng = np.random.default_rng(0)
            x = rng.uniform(0, 10, 50)
            y = 3 + 2 * x + rng.normal(0, 1, 50)

            b0, b1, lr = 0.0, 0.0, 0.01
            for step in range(1, 5001):
                error = b0 + b1 * x - y
                b0 -= lr * 2 * error.mean()
                b1 -= lr * 2 * (error * x).mean()
                if step in (1, 100, 1000, 5000):
                    mse = np.mean((b0 + b1 * x - y) ** 2)
                    print(f"step {step:>4}: b0 {b0:.4f} b1 {b1:.4f} mse {mse:.4f}")
            print("exact:", np.round(np.polyfit(x, y, 1)[::-1], 4))
            ''', result='''
            step    1: b0 0.2714 b1 1.7785 mse 17.0656
            step  100: b0 1.2387 b1 2.2745 mse 1.5340
            step 1000: b0 2.7333 b1 2.0559 mse 0.9935
            step 5000: b0 2.7575 b1 2.0523 mse 0.9934
            exact: [2.7575 2.0523]
            ''', run=True, chain=True),
        P('''After 5000 steps, gradient descent matches the exact solution to four decimals. The slope settles quickly,
           but the intercept takes about a thousand steps, another sign of uneven steepness: x ranges up to 10, so the
           loss is far more sensitive to the slope than to the intercept. For linear regression the exact solution
           is cheaper, but gradient descent works for losses that have no exact solution, such as logistic regression
           and neural networks, and it scales to datasets too large for the normal equations.'''),
        H('Feature scaling makes descent faster'),
        CODE('python', '''
            rng = np.random.default_rng(3)
            area = rng.uniform(40, 200, 50)
            rooms = rng.integers(1, 6, 50).astype(float)
            price = 10 + 1.5 * area + 8 * rooms + rng.normal(0, 10, 50)

            def descend(features, lr, steps=2000):
                Xd = np.column_stack([np.ones(len(features)), features])
                w = np.zeros(Xd.shape[1])
                for _ in range(steps):
                    w = w - lr * 2 * Xd.T @ (Xd @ w - price) / len(price)
                    if not np.all(np.isfinite(w)):
                        return "diverged"
                return f"mse {np.mean((Xd @ w - price) ** 2):.1f}"

            raw = np.column_stack([area, rooms])
            scaled = (raw - raw.mean(axis=0)) / raw.std(axis=0)
            print("raw, lr 1e-4:", descend(raw, 1e-4))
            print("raw, lr 5e-5:", descend(raw, 5e-5))
            print("scaled, lr 0.1:", descend(scaled, 0.1))
            Xd = np.column_stack([np.ones(50), raw])
            exact = np.linalg.lstsq(Xd, price, rcond=None)[0]
            print(f"exact least squares: mse {np.mean((Xd @ exact - price) ** 2):.1f}")
            ''', result='''
            raw, lr 1e-4: diverged
            raw, lr 5e-5: mse 194.6
            scaled, lr 0.1: mse 114.9
            exact least squares: mse 114.9
            ''', run=True, chain=True),
        P('''With raw features, floor area runs into the hundreds while rooms run from 1 to 5, so the loss is extremely
           steep in the area direction and nearly flat in the others. A learning rate of 1e-4 already diverges, and
           5e-5 is stable but after 2000 steps still far from the optimum. After standardising, every direction has
           similar steepness, a learning rate of 0.1 is safe, and the same 2000 steps reach the exact solution. The
           elongated bowl of the plot above is exactly what scaling fixes.'''),
        H('Variants you will meet'),
        TABLE(['Variant', 'Gradient computed on', 'Why use it'], [
            ['Batch gradient descent', 'the whole training set', 'exact gradients; fine for small data'],
            ['Stochastic gradient descent (SGD)', 'one example at a time', 'cheap steps on huge data; the noise can help escape poor regions'],
            ['Mini-batch gradient descent', 'a batch of, say, 32 to 512 examples', 'the standard in deep learning: efficient on GPUs and stable enough'],
            ['Momentum and Adam', 'mini-batches, with a running memory of past gradients', 'smooth out zigzags and adapt the step size per parameter'],
        ]),
        P('''Two more ideas complete the picture. The loss of linear and logistic regression is convex, shaped like a
           single bowl, so gradient descent with a suitable learning rate always reaches the global minimum. The
           losses of neural networks are not convex and have many valleys and flat regions, yet gradient descent still
           finds good solutions in practice. And descent needs a stopping rule: a fixed number of steps, a gradient
           close to zero, or, best for generalisation, no further improvement on validation data, which is called
           early stopping.'''),
        H('Common mistakes'),
        LIST(
            'Adding the gradient instead of subtracting it, which climbs the loss.',
            'Keeping a learning rate after the loss starts rising or becomes nan.',
            'Running gradient descent on unscaled features and concluding that the model is poor.',
            'Stopping on training loss alone, when validation loss is what matters for a model in use.',
        ),
        EX('ex1', 'Gradient descent in one dimension',
           'Minimise a simple function.',
           '''Minimise f(x) = (x - 5) squared, whose derivative is 2(x - 5), starting from x = 0 with learning rate 0.2
              for 10 steps. Print x with four decimals in the format shown.''',
           solution='''
            x = 0.0
            for _ in range(10):
                x = x - 0.2 * 2 * (x - 5)
            print(f"x after 10 steps {x:.4f}")
            ''',
           expected='''
            x after 10 steps 4.9698
            ''',
           hint='The update is x = x - learning rate × derivative.',
           hints=['Each step multiplies the distance to 5 by 1 - 2 × 0.2 = 0.6.'],
           checks=['0.2 * 2 * (x - 5)', 'range(10)'],
           starter='''
            x = 0.0
            ''',
           explanation='''After 10 steps the distance to the minimum is 5 × 0.6 to the power 10, about 0.03, so x is
              4.97. More steps or a learning rate closer to 0.5 would get closer.'''),
        EX('ex2', 'Linear regression by gradient descent',
           'Fit an intercept and a slope and compare with the exact fit.',
           '''For the five points (x, y) given, run 2000 steps of gradient descent with learning rate 0.05 from
              b0 = b1 = 0, using the gradients 2 × mean(error) for b0 and 2 × mean(error × x) for b1, where error is
              b0 + b1 x - y. Print both with four decimals, then the exact fit from np.polyfit(xs, ys, 1)[::-1] rounded
              to four decimals.''',
           solution='''
            import numpy as np

            xs = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
            ys = np.array([2.2, 4.1, 6.2, 7.9, 10.1])
            b0 = b1 = 0.0
            for _ in range(2000):
                error = b0 + b1 * xs - ys
                b0 -= 0.05 * 2 * error.mean()
                b1 -= 0.05 * 2 * (error * xs).mean()
            print(f"gd: b0 {b0:.4f}, b1 {b1:.4f}")
            print("polyfit:", np.round(np.polyfit(xs, ys, 1)[::-1], 4))
            ''',
           expected='''
            gd: b0 0.2200, b1 1.9600
            polyfit: [0.22 1.96]
            ''',
           hint='Compute the error once per step and use it for both updates.',
           hints=['polyfit returns the slope first; [::-1] reverses it to intercept, slope.'],
           checks=['error.mean()', '(error * xs).mean()', 'np.polyfit(xs, ys, 1)'],
           starter='''
            import numpy as np

            xs = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
            ys = np.array([2.2, 4.1, 6.2, 7.9, 10.1])
            ''',
           explanation='''Gradient descent reaches the exact least-squares line, intercept 0.22 and slope 1.96. With a
              learning rate of 0.2 instead of 0.05, this run would diverge: try it and watch the numbers explode.'''),
        SUMMARY(
            'Gradient descent repeats w = w - learning rate × gradient until the loss stops improving.',
            'Too small a learning rate is slow; too large overshoots, zigzags or diverges.',
            'Uneven steepness across directions slows descent; standardising features fixes most of it.',
            'Gradient descent reaches the exact least-squares solution and also works where no exact solution exists.',
            'SGD and mini-batches use part of the data per step; momentum and Adam smooth and adapt the steps.',
        ),
    ])

LESSONS = [L4, L5, L6]

QUIZ = quiz('mth-m2-quiz', 'Module 2 quiz: Derivatives and optimisation', 'mth-m2', difficulty='Beginner', minutes=10, questions=[
    Q('mcq', 'What does the derivative of a function at a point measure?',
      ['The value of the function there', 'The slope of the function there: how fast the output changes with the input',
       'The area under the curve', 'The average of the function'], 1,
      '''The derivative is the slope of the tangent line at that point.''',
      ('mml-book', 'Section 5.1')),
    Q('math', 'What is the derivative of f(x) = 3x squared + 2x - 7 at x = 1?',
      ['8', '5', '6', '-2'], 0,
      '''f'(x) = 6x + 2, which is 8 at x = 1.''',
      ('d2l', 'Section 2.4')),
    Q('true-false', 'True or false: a point where the derivative is zero is always a minimum.',
      ['True', 'False'], 1,
      '''It can also be a maximum or a flat point that is neither; check the sign on either side.''',
      ('mml-book', 'Section 5.1')),
    Q('scenario', 'A regression model is trained to minimise absolute error instead of squared error. What does it estimate for each input?',
      ['The conditional mean', 'The conditional median', 'The mode', 'The variance'], 1,
      '''The median minimises absolute error, just as the mean minimises squared error.''',
      ('dl-book', 'Section 5.5, Maximum likelihood estimation')),
    Q('mcq', 'In which direction does the gradient of a function point?',
      ['Towards the minimum', 'In the direction of steepest increase', 'Along a contour line', 'Always along the first axis'], 1,
      '''The gradient points uphill; gradient descent moves against it.''',
      ('mml-book', 'Section 5.2')),
    Q('math', 'Using the chain rule, what is the derivative of (2x + 3) squared at x = 1?',
      ['20', '10', '25', '4'], 0,
      '''The outer derivative is 2(2x + 3) = 10 at x = 1, times the inner derivative 2, gives 20.''',
      ('d2l', 'Section 2.4, The chain rule')),
    Q('code-output', 'What does this print?',
      ['1.0', '2.0', '0.0', '-2.0'], 0,
      '''Starting at 0 with gradient 2(x - 2) = -4, one step of size 0.25 moves to 0 + 0.25 × 4 = 1.0.''',
      ('d2l', 'Chapter 12, Gradient descent'),
      code='''
        x = 0.0
        x = x - 0.25 * 2 * (x - 2)
        print(x)
        '''),
    Q('scenario', 'During training, the loss rises with every step and then becomes nan. What is the most likely fix?',
      ['Increase the learning rate', 'Lower the learning rate', 'Train for more steps', 'Remove the intercept'], 1,
      '''A rising loss usually means the steps overshoot; a smaller learning rate stops the divergence.''',
      ('google-mlcc', 'Learning rate')),
    Q('find-the-bug', 'This loop is meant to minimise the loss, but the loss grows. What is wrong?',
      ['The learning rate must be negative', 'The update adds the gradient instead of subtracting it', 'The gradient should be squared', 'range(100) is too short'],
      1, '''Adding the gradient moves uphill. The update should be w = w - lr * grad.''',
      ('dl-book', 'Section 4.3'),
      code='''
        for _ in range(100):
            grad = compute_gradient(w)
            w = w + lr * grad
        '''),
    Q('multiple-answer', '''Which statements are true? (1) Standardising features usually lets gradient descent use a
       larger learning rate. (2) Mini-batch gradient descent computes each step on part of the data. (3) Gradient
       descent can only fit linear models. (4) The loss of linear regression is convex.''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''Gradient descent trains neural networks as well; the other three statements are true.''',
      ('d2l', 'Chapter 12')),
])
