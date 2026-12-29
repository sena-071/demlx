"""Mathematics for Machine Learning, module 1: notation, vectors and matrices."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('mth-m1', 'Notation, Vectors and Matrices')

L1 = lesson(
    'mth-l1', 'Reading Mathematical Notation', 'mth-m1',
    objectives=[
        'Read subscripts, sums and products and say in words what a formula computes',
        'Translate a formula into a Python loop and then into one line of NumPy',
        'Recognise the conventional meaning of common symbols in machine learning texts',
        'Explain what a function, its minimum and the argmin of a function are',
    ],
    prerequisites=[
        'Python Foundations: lists, loops and functions',
        'School algebra: variables, powers and brackets',
    ],
    references=[
        ('mml-book', 'Chapter 1, Introduction and Motivation'),
        ('d2l', 'Notation'),
        ('numpy-basics', 'NumPy: the absolute basics for beginners'),
    ],
    blocks=[
        P('''Mathematical notation is a compressed language. A single line in a machine learning paper or in the
           scikit-learn documentation can describe a calculation that takes ten lines of Python. Many people find
           that line intimidating, not because the idea behind it is hard, but because they cannot yet read the
           language. This lesson teaches the vocabulary you need for the rest of this course and for every later
           course: indices, sums, products, functions and a handful of symbols. Each piece of notation is translated
           into Python, first as an explicit loop and then as NumPy, because code is a language you already read.'''),
        P('''Here is the plan. You will learn to read a formula from the inside out, the way you read a nested
           function call. You will meet the summation sign, which appears in almost every formula in statistics and
           machine learning. You will see functions as rules that turn inputs into outputs, and you will meet the idea
           of minimising a function, which is what "training a model" means. None of this needs more than school
           algebra.'''),
        H('Variables, indices and subscripts'),
        P('''A dataset is a list of values. Mathematics names the whole list with one letter, usually x, and refers to
           its elements by position with a subscript: x with subscript 1 is the first value, x with subscript i is the
           value at a general position i, and n is the number of values. Python lists start at 0, while most
           mathematics starts at 1, so the mathematical x_1 is Python's x[0]. That off-by-one difference is the most
           common source of confusion when translating formulas into code.'''),
        TABLE(['Notation', 'Read as', 'In Python'], [
            ['x_i', 'the i-th value of x', 'x[i - 1] if counting from 1, or x[i] in a loop over range(n)'],
            ['n', 'the number of values', 'len(x)'],
            [r'\bar{x}', 'x bar, the mean of x', 'np.mean(x)'],
            [r'\hat{y}', 'y hat, a predicted value of y', 'model.predict(X)'],
            [r'\sum_{i=1}^{n}', 'the sum over i from 1 to n', 'sum(...) or np.sum(...)'],
            [r'\prod_{i=1}^{n}', 'the product over i from 1 to n', 'math.prod(...) or np.prod(...)'],
            [r'x \in \mathbb{R}^d', 'x is a list of d real numbers', 'an array of shape (d,)'],
            [r'\lVert x \rVert', 'the length (norm) of x', 'np.linalg.norm(x)'],
        ]),
        H('The summation sign'),
        P('''The capital Greek letter sigma means "add up". Underneath it, i = 1 says where the counter starts;
           above it, n says where it stops; to its right is the expression to add for each value of the counter. Read
           it as a for loop: for i from 1 to n, add the expression to a running total. The mean, the first formula in
           every statistics course, is a sum divided by n.'''),
        F(r'\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i',
          (r'\bar{x}', 'the mean of the values'),
          ('n', 'the number of values'),
          ('x_i', 'the value at position i')),
        P('''The variance uses a sum too, but the expression inside is more interesting: for each value, subtract the
           mean and square the result. Read it from the inside out: first x_i minus x bar, then squared, then summed
           over all i, then divided by n - 1.'''),
        F(r's^2 = \frac{1}{n-1}\sum_{i=1}^{n}(x_i - \bar{x})^2',
          ('s^2', 'the sample variance'),
          (r'(x_i - \bar{x})^2', 'the squared distance of each value from the mean')),
        CODE('python', '''
            import numpy as np

            x = [4, 8, 15, 16, 23, 42]
            total = 0
            for i in range(len(x)):          # the sum, written as a loop
                total += x[i]
            print(total, sum(x), np.sum(x))

            n = len(x)
            mean = sum(x) / n
            print(f"mean {mean:.2f}")
            var = sum((xi - mean) ** 2 for xi in x) / (n - 1)
            print(f"variance {var:.2f}, numpy {np.var(x, ddof=1):.2f}")
            ''', result='''
            108 108 108
            mean 18.00
            variance 182.00, numpy 182.00
            ''', run=True, chain=True),
        P('''The loop, the built-in sum and NumPy give the same total. The variance line is a direct transcription of
           the formula: the generator expression is the part to the right of the sigma, and dividing by n - 1 is the
           fraction in front. NumPy needs ddof=1 to divide by n - 1 instead of n; lesson 2 of Statistical Inference
           explains why that correction exists.'''),
        H('The product sign'),
        P('''The capital Greek letter pi means "multiply together", in exactly the same way that sigma means "add
           up". Products appear when independent events must all happen. If three independent checks in a pipeline
           pass with probabilities 0.9, 0.8 and 0.95, the probability that all three pass is their product.'''),
        CODE('python', '''
            p = [0.9, 0.8, 0.95]
            print(f"{np.prod(p):.3f}")
            ''', result='''
            0.684
            ''', run=True, chain=True),
        P('''Multiplying many probabilities quickly gives numbers too small for a computer to store accurately, which
           is why machine learning almost always works with the logarithm of a product instead. The logarithm turns a
           product into a sum, and sums are numerically safe. You will meet this again in module 3, where the
           log-likelihood becomes the loss function that a model minimises.'''),
        H('Functions'),
        P('''A function is a rule that turns an input into an output. Writing f(x) = 3x squared - 2x + 1 defines a
           rule called f; f(2) means "apply the rule to 2". A machine learning model is a function too: it takes the
           features of a house and returns a predicted price. Its rule contains numbers called parameters, or
           weights, that training adjusts. When you see f with a subscript theta, or f(x; w), the symbols after the
           semicolon or in the subscript are those parameters.'''),
        CODE('python', '''
            def f(x):
                return 3 * x ** 2 - 2 * x + 1

            print([f(v) for v in [-1, 0, 1, 2]])
            ''', result='''
            [6, 1, 2, 9]
            ''', run=True, chain=True),
        H('Minimum and argmin'),
        P('''Two pieces of notation describe the best value of a function. The minimum, min f(x), is the smallest
           output the function can produce. The argmin, argmin f(x), is the input that produces it: the argument at
           which the minimum is reached. Training a model is an argmin problem: find the weights w that make the loss
           as small as possible. A crude but honest way to find an argmin is to try many inputs and keep the best.'''),
        F(r'x^{*} = \underset{x}{\arg\min}\; f(x)',
          (r'x^{*}', 'the input at which f is smallest'),
          (r'\arg\min', 'the argument of the minimum: an input, not an output')),
        CODE('python', '''
            xs = np.linspace(-2, 2, 401)              # 401 evenly spaced inputs
            ys = f(xs)
            print(f"min value {ys.min():.4f} at x = {xs[ys.argmin()]:.2f}")
            ''', result='''
            min value 0.6667 at x = 0.33
            ''', run=True, chain=True),
        P('''The smallest output is 0.667, at the input x = 0.33, which is 1/3. NumPy even uses the same names: min
           returns the smallest value and argmin returns its position. Trying every input works in one dimension, but
           a model with a million weights cannot be searched this way, which is why module 2 introduces derivatives
           and gradient descent.'''),
        H('Symbols you will meet often'),
        TABLE(['Symbol', 'Name', 'Usual meaning in ML'], [
            [r'\theta, w', 'theta, w', 'model parameters or weights'],
            [r'\alpha, \eta', 'alpha, eta', 'a learning rate or a regularisation strength'],
            [r'\lambda', 'lambda', 'regularisation strength, or the rate of a Poisson distribution'],
            [r'\mu, \sigma', 'mu, sigma', 'the mean and standard deviation of a distribution'],
            [r'\epsilon', 'epsilon', 'noise, or a very small number'],
            [r'\mathcal{L}', 'calligraphic L', 'a loss function'],
            [r'\nabla', 'nabla', 'the gradient (module 2)'],
            [r'\approx', 'approximately equal', 'equal up to rounding or approximation'],
        ]),
        P('''These conventions are habits, not laws: one author's lambda is another author's alpha. When a symbol is
           unclear, look for the sentence that defines it, usually just before or after the formula. Good writers
           always define their symbols, and this course does so in the "where" list under every formula.'''),
        H('A formula from machine learning'),
        P('''With these pieces you can read the core of a linear model, the weighted sum that appears in linear
           regression, logistic regression and every neuron of a neural network.'''),
        F(r'z = \sum_{j=1}^{d} w_j x_j + b',
          ('x_j', 'the j-th feature of one example, such as the floor area of a house'),
          ('w_j', 'the weight that the model gives to feature j'),
          ('b', 'the bias, a constant added to every prediction'),
          ('d', 'the number of features')),
        P('''Read it in words: multiply each feature by its weight, add up the products, then add the bias. The index
           j runs over features, not over examples, which is why it is a different letter from the i used for rows of
           a dataset. In lesson 2 you will see that this sum has a name, the dot product, and NumPy computes it with
           a single operator.'''),
        H('Common mistakes'),
        LIST(
            'Forgetting that mathematics usually counts from 1 and Python from 0.',
            'Reading a sum from left to right instead of from the inside out.',
            'Confusing min (the smallest output) with argmin (the input that gives it).',
            'Dividing by n where a formula says n - 1, or the reverse; NumPy\'s np.var divides by n unless ddof=1.',
            'Assuming a symbol has the same meaning in every text instead of finding where it is defined.',
        ),
        EX('ex1', 'Mean and standard deviation from the formula',
           'Translate two formulas into Python.',
           '''For the list x, compute the mean as the sum divided by n, and the sample standard deviation as the square
              root of the sum of squared deviations divided by n - 1, using only plain Python. Print both, then the
              same two numbers from NumPy (np.mean, np.std with ddof=1), in the format shown.''',
           solution='''
            import numpy as np

            x = [12, 15, 11, 18, 14]
            n = len(x)
            mean = sum(x) / n
            sd = (sum((xi - mean) ** 2 for xi in x) / (n - 1)) ** 0.5
            print(f"mean {mean:.2f}, sd {sd:.4f}")
            print(f"numpy: mean {np.mean(x):.2f}, sd {np.std(x, ddof=1):.4f}")
            ''',
           expected='''
            mean 14.00, sd 2.7386
            numpy: mean 14.00, sd 2.7386
            ''',
           hint='Raising to the power 0.5 takes a square root.',
           hints=['Compute the mean first, because every term of the second sum needs it.',
                  'np.std divides by n unless you pass ddof=1.'],
           checks=['sum(x) / n', '(n - 1)', 'np.std(x, ddof=1)'],
           starter='''
            import numpy as np

            x = [12, 15, 11, 18, 14]
            ''',
           explanation='''The squared deviations are 4, 1, 9, 16 and 0, which sum to 30; 30 / 4 = 7.5 and its square
              root is 2.739. Writing the formula by hand once makes it clear what the library is doing.'''),
        EX('ex2', 'A weighted sum',
           'Compute the output of a linear model for one example.',
           '''w holds three weights, x one example's three features and b the bias. Compute
              z = w_1 x_1 + w_2 x_2 + w_3 x_3 + b with a generator expression and zip, print it with two decimals,
              then print the same value computed with np.dot(w, x) + b.''',
           solution='''
            import numpy as np

            w = [0.4, -1.2, 2.0]
            x = [3.0, 1.5, 0.5]
            b = 0.7
            z = sum(wi * xi for wi, xi in zip(w, x)) + b
            print(f"z = {z:.2f}")
            print(f"numpy: {np.dot(w, x) + b:.2f}")
            ''',
           expected='''
            z = 1.10
            numpy: 1.10
            ''',
           hint='zip(w, x) pairs each weight with its feature.',
           hints=['The products are 1.2, -1.8 and 1.0.'],
           checks=['zip(w, x)', 'np.dot(w, x)'],
           starter='''
            import numpy as np

            w = [0.4, -1.2, 2.0]
            x = [3.0, 1.5, 0.5]
            b = 0.7
            ''',
           explanation='''1.2 - 1.8 + 1.0 + 0.7 = 1.1. The second feature has a negative weight, so increasing it
              lowers the output. This weighted sum is the dot product of lesson 2.'''),
        SUMMARY(
            'Subscripts name positions in a list; mathematics usually counts from 1, Python from 0.',
            'The sigma sign means add up and the pi sign means multiply together; read both as loops.',
            'Read formulas from the inside out, like nested function calls.',
            'A function is a rule from inputs to outputs; a model is a function with adjustable parameters.',
            'min is the smallest output; argmin is the input that gives it. Training a model is an argmin problem.',
        ),
    ])

L2 = lesson(
    'mth-l2', 'Vectors: Length, Direction and Similarity', 'mth-m1',
    objectives=[
        'Represent data points as vectors and add and scale them',
        'Compute the Euclidean and Manhattan lengths of a vector and the distance between two vectors',
        'Compute a dot product and a cosine similarity and explain what each measures',
        'Explain why feature scaling changes distances and what that means for distance-based models',
    ],
    prerequisites=[
        'Lesson 1 of this course: notation and sums',
        'NumPy arrays (Python Foundations or Data Cleaning with Pandas)',
    ],
    references=[
        ('mml-book', 'Chapter 3, Analytic Geometry: norms, inner products, angles'),
        ('numpy-linalg', 'numpy.linalg.norm and numpy.dot'),
        ('sklearn-neighbors', '1.6 Nearest neighbors'),
        ('sklearn-preprocessing', '7.3 Preprocessing data: standardization'),
    ],
    blocks=[
        P('''In machine learning, almost everything is a vector. A house with three features, floor area, number of
           rooms and age, is a list of three numbers. A document can be a list of word counts. A word in a language
           model is a list of several hundred numbers called an embedding. Once data are vectors, geometric questions
           become useful questions about data: how far apart are two customers, which product is most similar to this
           one, which direction does the data spread in? This lesson gives you the tools to answer them.'''),
        H('Two ways to see a vector'),
        P('''A vector is an ordered list of numbers, such as a = (3, 4). You can see it as a point, the location three
           steps along the first axis and four steps along the second. You can also see it as an arrow from the
           origin to that point, which has a length and a direction. Both views are useful. The point view suits
           datasets, where each row is a point in feature space; the arrow view suits operations such as adding
           vectors and measuring angles between them.'''),
        P('''Two operations work element by element. Adding two vectors adds matching elements, and multiplying a
           vector by a number, a scalar, multiplies every element. Geometrically, adding b to a means placing the
           arrow b at the tip of a; scaling stretches or shrinks the arrow without turning it, or reverses it if the
           number is negative.'''),
        CODE('python', '''
            import numpy as np

            a = np.array([3.0, 4.0])
            b = np.array([4.0, 3.0])
            print(a + b, 2 * a, -a)
            ''', result='''
            [7. 7.] [6. 8.] [-3. -4.]
            ''', run=True, chain=True),
        H('Length: the norm'),
        P('''The length of a vector, called its norm, comes from Pythagoras' theorem. The arrow (3, 4) is the
           hypotenuse of a right-angled triangle with sides 3 and 4, so its length is the square root of 9 + 16, which
           is 5. In more dimensions the formula is the same: square every element, add, take the square root.'''),
        F(r'\lVert a \rVert_2 = \sqrt{\sum_{j=1}^{d} a_j^2}, \qquad \lVert a \rVert_1 = \sum_{j=1}^{d} \lvert a_j \rvert',
          (r'\lVert a \rVert_2', 'the Euclidean (L2) norm: the straight-line length'),
          (r'\lVert a \rVert_1', 'the Manhattan (L1) norm: the sum of absolute values, like walking along city blocks'),
          ('d', 'the number of elements')),
        CODE('python', '''
            print(np.linalg.norm(a), np.sqrt(np.sum(a ** 2)), np.abs(a).sum())
            ''', result='''
            5.0 5.0 7.0
            ''', run=True, chain=True),
        P('''The distance between two points is the norm of their difference. Euclidean distance is the length of the
           straight line between them; Manhattan distance is the length of a path that moves only along the axes. Both
           appear in machine learning: k-nearest neighbours uses Euclidean distance by default, and the L1 and L2
           norms of a weight vector are exactly the penalties of lasso and ridge regression in later courses.'''),
        CODE('python', '''
            p1 = np.array([1.0, 2.0])
            p2 = np.array([4.0, 6.0])
            print(f"euclidean {np.linalg.norm(p1 - p2):.1f}, manhattan {np.abs(p1 - p2).sum():.1f}")
            ''', result='''
            euclidean 5.0, manhattan 7.0
            ''', run=True, chain=True),
        H('The dot product'),
        P('''The dot product of two vectors multiplies matching elements and adds the results. You met it in lesson 1
           as the weighted sum of a linear model. It also has a geometric meaning: it equals the product of the two
           lengths and the cosine of the angle between the arrows. When two vectors point the same way, the cosine is
           1 and the dot product is as large as it can be; at right angles it is 0; pointing in opposite directions it
           is negative.'''),
        F(r'a \cdot b = \sum_{j=1}^{d} a_j b_j = \lVert a \rVert\,\lVert b \rVert \cos\theta',
          (r'a \cdot b', 'the dot product, a single number'),
          (r'\theta', 'the angle between the two arrows')),
        CODE('python', '''
            print(a @ b, np.dot(a, b))
            cos = a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
            print(f"cos {cos:.2f}, angle {np.degrees(np.arccos(cos)):.1f} degrees")
            ''', result='''
            24.0 24.0
            cos 0.96, angle 16.3 degrees
            ''', run=True, chain=True),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fig, ax = plt.subplots(figsize=(5, 5))
            arrows = [(a, "a = (3, 4)", "#0072B2"), (b, "b = (4, 3)", "#D55E00"), (a + b, "a + b = (7, 7)", "#009E73")]
            for vec, name, color in arrows:
                ax.annotate("", xy=vec, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=color, lw=2))
            ax.text(1.0, 4.3, "a = (3, 4)")
            ax.text(4.2, 2.3, "b = (4, 3)")
            ax.text(4.6, 7.4, "a + b = (7, 7)")
            ax.plot([3, 7], [4, 7], linestyle="--", color="#9CA3AF", linewidth=1.2)
            ax.set_xlim(0, 8.5)
            ax.set_ylim(0, 8.5)
            ax.set_aspect("equal")
            ax.set_xlabel("first element")
            ax.set_ylabel("second element")
            ''', result='', run=True, chain=True, figure='mth-vectors'),
        FIG('mth-vectors', 'A square plot with three arrows from the origin: a to the point (3, 4), b to the point (4, 3), and a + b to the point (7, 7). A dashed line from the tip of a to (7, 7) shows b placed at the end of a. The arrows a and b are close together, with a small angle between them.',
            '''Vectors as arrows. Adding b to a places b at the tip of a (dashed line). The small angle between a and b,
               about 16 degrees, is why their cosine similarity is high, 0.96.'''),
        H('Cosine similarity'),
        P('''Dividing the dot product by both lengths leaves the cosine of the angle, a number between -1 and 1 that
           measures direction only. This cosine similarity is the standard way to compare documents and embeddings,
           because it ignores length. A long document and a short one about the same topic point in the same
           direction even though one vector is much longer.'''),
        CODE('python', '''
            def cosine(u, v):
                return u @ v / (np.linalg.norm(u) * np.linalg.norm(v))

            # word counts for: data, model, pipeline, football
            doc1 = np.array([3, 2, 1, 0])
            doc2 = np.array([6, 4, 2, 0])            # the same topic, twice as long
            doc3 = np.array([0, 0, 1, 5])            # a different topic
            print(f"doc1 vs doc2 {cosine(doc1, doc2):.3f}, doc1 vs doc3 {cosine(doc1, doc3):.3f}")
            print(f"euclidean doc1-doc2 {np.linalg.norm(doc1 - doc2):.3f}, doc1-doc3 {np.linalg.norm(doc1 - doc3):.3f}")
            ''', result='''
            doc1 vs doc2 1.000, doc1 vs doc3 0.052
            euclidean doc1-doc2 3.742, doc1-doc3 6.164
            ''', run=True, chain=True),
        P('''doc2 is doc1 with every count doubled, so its cosine similarity with doc1 is exactly 1: same direction,
           same topic. Their Euclidean distance, 3.7, is not zero, because the lengths differ. Which measure is right
           depends on the question. For "is this about the same thing?", direction matters and cosine is the better
           choice; for "are these two customers alike in amount and kind of spending?", length matters too.'''),
        H('Scale changes distance'),
        P('''Distances add up differences across all features, so a feature measured in large units dominates. Below,
           two people are described by height in centimetres and yearly income in ouguiya.'''),
        CODE('python', '''
            person1 = np.array([170.0, 65000.0])
            person2 = np.array([180.0, 65500.0])      # 10 cm taller, 500 more income
            person3 = np.array([171.0, 70000.0])      # 1 cm taller, 5000 more income
            print(f"{np.linalg.norm(person1 - person2):.1f} {np.linalg.norm(person1 - person3):.1f}")
            ''', result='''
            500.1 5000.0
            ''', run=True, chain=True),
        P('''The height difference contributes almost nothing; distance is nearly the income difference alone. A
           k-nearest neighbours model on these raw features would ignore height entirely. Standardising each feature,
           subtracting its mean and dividing by its standard deviation, puts features on comparable scales before
           distances are computed. That is why distance-based models such as k-NN, k-means and support vector
           machines are almost always used after a StandardScaler, while tree models, which compare one feature at a
           time, do not need it.'''),
        WARN('''Fit the scaler on the training data only, then apply it to validation and test data. Fitting it on
                all the data lets information from the test set leak into training, a mistake covered in Models That
                Survive Contact.'''),
        H('Vectors throughout machine learning'),
        LIST(
            'Feature vectors: each row of a dataset is a point in a space with one axis per feature.',
            'Weight vectors: a linear model\'s weights form a vector, and its prediction is the dot product of weights and features.',
            'Embeddings: language and recommendation models represent words, products and users as vectors, and similar items get similar directions.',
            'Gradients: in module 2, the direction in which a loss increases fastest is itself a vector with one entry per weight.',
        ),
        P('''Because all of these are vectors, the same three tools, length, distance and the dot product, answer
           questions about data, models and training alike.'''),
        H('Common mistakes'),
        LIST(
            'Comparing documents or embeddings with Euclidean distance when only direction matters.',
            'Computing distances on unscaled features measured in very different units.',
            'Confusing the element-wise product a * b with the dot product a @ b.',
            'Forgetting that cosine similarity is undefined for a vector of zeros, whose length is 0.',
        ),
        EX('ex1', 'Cosine similarity',
           'Write a function and test it on three pairs.',
           '''Write cosine(u, v) that converts both inputs to float arrays and returns their dot product divided by the
              product of their norms, as a Python float. Print the similarity of ([1, 0], [0, 1]), ([1, 2, 3],
              [2, 4, 6]) and ([1, 2], [-1, -2]) with three decimals, separated by spaces.''',
           solution='''
            import numpy as np

            def cosine(u, v):
                u, v = np.asarray(u, float), np.asarray(v, float)
                return float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))

            print(f"{cosine([1, 0], [0, 1]):.3f} {cosine([1, 2, 3], [2, 4, 6]):.3f} {cosine([1, 2], [-1, -2]):.3f}")
            ''',
           expected='''
            0.000 1.000 -1.000
            ''',
           hint='np.asarray(u, float) turns a list into a float array.',
           hints=['Right angles give 0, the same direction gives 1 and opposite directions give -1.'],
           checks=['np.linalg.norm(u)', 'u @ v'],
           starter='''
            import numpy as np

            def cosine(u, v):
                ...
            ''',
           explanation='''The three pairs cover the three landmark cases: perpendicular, identical direction with
              different length, and opposite direction. A real implementation should also guard against zero
              vectors.'''),
        EX('ex2', 'The nearest point',
           'Find the closest stored point to a query, as k-NN does.',
           '''points holds four points, one per row, and q is a query point. Compute the Euclidean distance from q to
              every point in one line with np.linalg.norm(points - q, axis=1), print the distances rounded to three
              decimals, then print the index of the nearest point and the point itself.''',
           solution='''
            import numpy as np

            points = np.array([[2.0, 3.0], [5.0, 1.0], [1.0, 1.0], [4.0, 4.0]])
            q = np.array([3.0, 2.0])
            d = np.linalg.norm(points - q, axis=1)
            print(np.round(d, 3))
            print("nearest:", int(d.argmin()), points[d.argmin()])
            ''',
           expected='''
            [1.414 2.236 2.236 2.236]
            nearest: 0 [2. 3.]
            ''',
           hint='points - q subtracts q from every row, thanks to broadcasting.',
           hints=['axis=1 computes one norm per row.', 'argmin returns the position of the smallest distance.'],
           checks=['np.linalg.norm(points - q, axis=1)', 'argmin()'],
           starter='''
            import numpy as np

            points = np.array([[2.0, 3.0], [5.0, 1.0], [1.0, 1.0], [4.0, 4.0]])
            q = np.array([3.0, 2.0])
            ''',
           explanation='''Three points tie at distance 2.236, the square root of 5, but point 0 is closer at 1.414.
              k-nearest neighbours does exactly this for every query, then lets the k closest points vote.'''),
        SUMMARY(
            'A vector is a list of numbers, seen as a point or as an arrow from the origin.',
            'The L2 norm is straight-line length; the L1 norm sums absolute values. Distance is the norm of a difference.',
            'The dot product multiplies matching elements and adds; it is large when vectors point the same way.',
            'Cosine similarity compares direction only and suits documents and embeddings.',
            'Scale features before using distances, fitting the scaler on training data only.',
        ),
    ])

L3 = lesson(
    'mth-l3', 'Matrices and Linear Systems', 'mth-m1',
    objectives=[
        'Read a dataset as a matrix and state the shapes that matrix operations need',
        'Compute a matrix-vector product and explain it as many dot products at once',
        'Multiply matrices, transpose them and explain why the order of multiplication matters',
        'Solve a linear system with np.linalg.solve and fit a least-squares line with the normal equations',
    ],
    prerequisites=[
        'Lesson 2 of this course: vectors and the dot product',
        'NumPy arrays and their shape attribute',
    ],
    references=[
        ('mml-book', 'Chapter 2, Linear Algebra: matrices and systems of linear equations'),
        ('numpy-linalg', 'numpy.linalg.solve, inv and lstsq'),
        ('isl', 'Section 3.1, Simple linear regression'),
        ('sklearn-linear', '1.1.1 Ordinary least squares'),
    ],
    blocks=[
        P('''A dataset with n rows and d features is a table of numbers, and mathematics calls a table of numbers a
           matrix. Writing data as a matrix is more than a change of name. It lets one short expression describe a
           calculation over every row at once, which is how libraries such as NumPy, scikit-learn and PyTorch achieve
           their speed. This lesson covers the matrix operations that machine learning uses constantly: the
           matrix-vector product, which makes predictions for a whole dataset; the matrix product and the transpose;
           and solving systems of linear equations, which is how linear regression finds its weights.'''),
        H('Shapes'),
        P('''A matrix with n rows and d columns has shape (n, d). Mathematics writes a matrix with a capital letter, X,
           and its element in row i and column j as x with subscript ij. In a dataset, each row is one example and
           each column one feature. Shapes are the first thing to check when matrix code fails: almost every error
           message from NumPy about matrices is a shape mismatch.'''),
        H('The matrix-vector product'),
        P('''Multiplying a matrix X of shape (n, d) by a vector w of length d gives a vector of length n. Its i-th
           element is the dot product of row i of X with w. For a linear model, that is the prediction for example i,
           so X @ w computes the predictions for the whole dataset at once.'''),
        F(r'(Xw)_i = \sum_{j=1}^{d} x_{ij} w_j',
          ('X', 'a matrix of shape (n, d): n examples, d features'),
          ('w', 'a vector of d weights'),
          (r'(Xw)_i', 'the i-th element of the result: the dot product of row i with w')),
        CODE('python', '''
            import numpy as np

            X = np.array([[1.0, 2.0],
                          [3.0, 4.0],
                          [5.0, 6.0]])
            w = np.array([0.5, -1.0])
            print(X.shape, w.shape, X @ w)
            print([float(X[i] @ w) for i in range(3)])     # the same, one row at a time
            ''', result='''
            (3, 2) (2,) [-1.5 -2.5 -3.5]
            [-1.5, -2.5, -3.5]
            ''', run=True, chain=True),
        P('''The inner dimensions must match: X has 2 columns and w has 2 elements. The result has one element per
           row. The loop and the matrix product agree, but on a million rows the matrix product is hundreds of times
           faster, because NumPy runs it in optimised compiled code.'''),
        H('Multiplying matrices'),
        P('''A matrix product A @ B is many matrix-vector products side by side: column j of the result is A times
           column j of B. The rule for shapes is that (n, k) times (k, m) gives (n, m): the inner dimensions must
           agree and disappear. Two consequences surprise beginners. First, the order matters: A @ B and B @ A are
           usually different, and one of them may not even exist. Second, the matrix product is not the
           element-wise product, which NumPy writes with *.'''),
        CODE('python', '''
            A = np.array([[2.0, 1.0], [1.0, 3.0]])
            B = np.array([[1.0, 0.0], [2.0, 1.0]])
            print(A @ B)
            print(B @ A)
            print(A * B)
            ''', result='''
            [[4. 1.]
             [7. 3.]]
            [[2. 1.]
             [5. 5.]]
            [[2. 0.]
             [2. 3.]]
            ''', run=True, chain=True),
        P('''The top-left element of A @ B is row 1 of A dotted with column 1 of B: 2 × 1 + 1 × 2 = 4. Swapping the
           order gives a different matrix, and the element-wise product is different again. When a result looks
           wrong, check which product you meant.'''),
        H('Transpose, identity and inverse'),
        P('''The transpose of X, written with a superscript T, swaps rows and columns, so shape (n, d) becomes (d, n).
           The product X transpose times X is a small (d, d) matrix that summarises how the features relate to each
           other, and it appears in the formula for linear regression below. The identity matrix I has ones on the
           diagonal and zeros elsewhere; multiplying by it changes nothing, like multiplying a number by 1. The
           inverse of a square matrix A, written A to the power -1, is the matrix that undoes A: A times its inverse
           is I. Not every matrix has an inverse, just as 0 has no reciprocal.'''),
        CODE('python', '''
            print(X.T.shape)
            print(X.T @ X)
            A_inv = np.linalg.inv(A)
            print(np.round(A_inv, 3))
            print(np.allclose(A @ A_inv, np.eye(2)))
            ''', result='''
            (2, 3)
            [[35. 44.]
             [44. 56.]]
            [[ 0.6 -0.2]
             [-0.2  0.4]]
            True
            ''', run=True, chain=True),
        P('''np.allclose is the right check, not ==, because floating-point arithmetic can leave tiny rounding errors
           such as 1e-17 where an exact zero is expected.'''),
        H('Solving a linear system'),
        P('''A system of linear equations asks for unknowns that satisfy several equations at once. A market stall
           sells bags of rice and bottles of oil: 2 bags and 3 bottles cost 340 ouguiya, 1 bag and 4 bottles cost 320.
           What does each cost? In matrix form, A x = c, where each row of A holds the quantities in one purchase,
           x the unknown prices and c the totals. (The prices are invented for the example.)'''),
        F(r'A x = c \quad\Longrightarrow\quad x = A^{-1} c',
          ('A', 'the known coefficients, one row per equation'),
          ('x', 'the unknowns'),
          ('c', 'the known right-hand sides')),
        CODE('python', '''
            A_buy = np.array([[2.0, 3.0], [1.0, 4.0]])
            c = np.array([340.0, 320.0])
            prices = np.linalg.solve(A_buy, c)
            print(prices, np.allclose(A_buy @ prices, c))
            ''', result='''
            [80. 60.] True
            ''', run=True, chain=True),
        P('''A bag of rice costs 80 and a bottle of oil 60, and multiplying back confirms both equations. Use
           np.linalg.solve rather than computing the inverse and multiplying: it is faster and more accurate, and
           numerical libraries almost never form an inverse explicitly.'''),
        H('Least squares: linear regression as a linear system'),
        P('''With more equations than unknowns, there is usually no exact solution. Thirty houses do not lie exactly
           on any line of price against size. Least squares chooses the weights that make the sum of squared errors as
           small as possible, and calculus (module 2) shows that those weights solve a small linear system, the
           normal equations. A column of ones in X provides the intercept.'''),
        F(r'(X^{\top} X)\, w = X^{\top} y',
          ('X', 'the data matrix with a first column of ones'),
          ('y', 'the observed targets'),
          ('w', 'the intercept and slope that minimise the sum of squared errors')),
        CODE('python', '''
            rng = np.random.default_rng(0)
            size = rng.uniform(40, 200, 30)                     # square metres
            price = 15 + 1.8 * size + rng.normal(0, 20, 30)    # synthetic prices, thousands of ouguiya
            Xd = np.column_stack([np.ones_like(size), size])
            w_normal = np.linalg.solve(Xd.T @ Xd, Xd.T @ price)
            w_lstsq, *_ = np.linalg.lstsq(Xd, price, rcond=None)
            print(np.round(w_normal, 3), np.round(w_lstsq, 3))

            from sklearn.linear_model import LinearRegression
            lr = LinearRegression().fit(size[:, None], price)
            print(round(float(lr.intercept_), 3), np.round(lr.coef_, 3))
            ''', result='''
            [20.896  1.797] [20.896  1.797]
            20.896 [1.797]
            ''', run=True, chain=True),
        P('''The normal equations, NumPy's least-squares solver and scikit-learn agree: an intercept of about 20.9 and
           a slope of 1.80 per square metre, close to the 15 and 1.8 used to simulate the data. scikit-learn's
           LinearRegression is, at heart, this linear algebra. In practice prefer lstsq or scikit-learn over the
           normal equations, which lose accuracy when features are strongly correlated.'''),
        H('Where matrices appear in machine learning'),
        LIST(
            'A dataset is a matrix X of shape (n, d); its predictions under a linear model are X @ w.',
            'A neural network layer is a matrix product followed by a non-linear function, repeated layer after layer.',
            'An image is a matrix of pixel values; a batch of images is a stack of matrices.',
            'Principal component analysis, in the Unsupervised Learning course, finds special directions of the matrix X transpose X.',
        ),
        H('Common mistakes'),
        LIST(
            'Multiplying matrices in the wrong order; A @ B is usually not B @ A.',
            'Using * when a matrix product @ was meant, or the reverse.',
            'Forgetting the column of ones, which fits a line through the origin.',
            'Computing an inverse explicitly instead of calling np.linalg.solve.',
            'Comparing floating-point results with == instead of np.allclose.',
        ),
        EX('ex1', 'Predictions for a whole dataset',
           'Use one matrix-vector product.',
           '''X holds four examples with two features each, w two weights and b a bias. Print the four predictions
              X @ w + b.''',
           solution='''
            import numpy as np

            X = np.array([[1.0, 0.5], [2.0, -1.0], [0.0, 3.0], [1.5, 1.5]])
            w = np.array([2.0, 0.5])
            b = -1.0
            print(X @ w + b)
            ''',
           expected='''
            [1.25 2.5  0.5  2.75]
            ''',
           hint='The shapes are (4, 2) and (2,), so the result has 4 elements.',
           hints=['Adding b adds it to every element.'],
           checks=['X @ w'],
           starter='''
            import numpy as np

            X = np.array([[1.0, 0.5], [2.0, -1.0], [0.0, 3.0], [1.5, 1.5]])
            w = np.array([2.0, 0.5])
            b = -1.0
            ''',
           explanation='''Row 1 gives 2 × 1 + 0.5 × 0.5 - 1 = 1.25, and so on. One expression computes every
              prediction; this is how model.predict works for linear models.'''),
        EX('ex2', 'Solve for unknown prices',
           'Set up and solve a two-equation system.',
           '''2 bags of rice and 3 bottles of oil cost 340; 1 bag and 4 bottles cost 320. Build the coefficient matrix A
              and the totals c, solve with np.linalg.solve, print the prices, then print whether A @ prices is close to
              c.''',
           solution='''
            import numpy as np

            A = np.array([[2.0, 3.0], [1.0, 4.0]])
            c = np.array([340.0, 320.0])
            prices = np.linalg.solve(A, c)
            print(prices)
            print(np.allclose(A @ prices, c))
            ''',
           expected='''
            [80. 60.]
            True
            ''',
           hint='Each row of A holds the quantities of one purchase.',
           hints=['np.linalg.solve(A, c) returns x such that A @ x equals c.'],
           checks=['np.linalg.solve(A, c)', 'np.allclose'],
           starter='''
            import numpy as np
            ''',
           explanation='''Checking the solution by multiplying back is a good habit for any solver: it confirms the
              set-up as well as the arithmetic.'''),
        SUMMARY(
            'A dataset is a matrix of shape (n, d); shapes must agree for every matrix operation.',
            'X @ w computes every row\'s dot product with w at once: the predictions of a linear model.',
            'Matrix multiplication is not commutative and is not the element-wise product.',
            'Solve linear systems with np.linalg.solve rather than an explicit inverse.',
            'Least squares solves the normal equations; LinearRegression is this linear algebra underneath.',
        ),
    ])

LESSONS = [L1, L2, L3]

QUIZ = quiz('mth-m1-quiz', 'Module 1 quiz: Notation, vectors and matrices', 'mth-m1', difficulty='Beginner', minutes=10, questions=[
    Q('mcq', 'How do you read the expression "sum from i = 1 to n of x_i squared"?',
      ['Square the sum of the values', 'Square each value, then add the squares', 'Add 1 to each value and square it', 'Multiply all values together'],
      1, '''The expression to the right of the sigma, x_i squared, is computed for each i and the results are added.''',
      ('mml-book', 'Chapter 1')),
    Q('code-output', 'What does this print?',
      ['[2 6] 10', '[2 6] 6', '[1 9] 10', '[2 6] [1 9]'], 0,
      '''x * 2 doubles each element of the array, and x @ x is the dot product 1 × 1 + 3 × 3 = 10.''',
      ('numpy-basics', 'Array operations'),
      code='''
        import numpy as np
        x = np.array([1, 3])
        print(x * 2, x @ x)
        '''),
    Q('true-false', 'True or false: argmin f(x) is the smallest value that the function f produces.',
      ['True', 'False'], 1,
      '''argmin is the input at which f is smallest; min is the smallest value itself.''',
      ('d2l', 'Notation')),
    Q('math', 'What is the Euclidean length of the vector (6, 8)?',
      ['10', '14', '48', '100'], 0,
      '''The square root of 36 + 64 = 100 is 10.''',
      ('mml-book', 'Section 3.1, Norms')),
    Q('mcq', 'Two documents have word-count vectors (2, 1, 0) and (4, 2, 0). What is their cosine similarity?',
      ['0', '0.5', '1', '2'], 2,
      '''The second vector is twice the first, so they point in exactly the same direction.''',
      ('mml-book', 'Section 3.4, Angles')),
    Q('scenario', '''A k-nearest neighbours model uses age in years and income in ouguiya, unscaled. What is the likely
       problem?''',
      ['None; k-NN is unaffected by units', 'Income differences dominate every distance, so age is effectively ignored',
       'Age dominates because it is listed first', 'The model cannot handle two features'],
      1, '''Distances add up squared differences, so the feature with the largest numbers dominates. Standardise first.''',
      ('sklearn-preprocessing', 'Standardization')),
    Q('mcq', 'A has shape (3, 4) and B has shape (4, 2). What is the shape of A @ B?',
      ['(3, 2)', '(4, 4)', '(2, 3)', 'It is not defined'], 0,
      '''(3, 4) times (4, 2): the inner 4s match and disappear, leaving (3, 2).''',
      ('numpy-linalg', 'matmul')),
    Q('true-false', 'True or false: for square matrices A and B, A @ B always equals B @ A.',
      ['True', 'False'], 1,
      '''Matrix multiplication is generally not commutative; the lesson showed two different results.''',
      ('mml-book', 'Section 2.2, Matrices')),
    Q('find-the-bug', '''This code is meant to fit an intercept and a slope by least squares, but the fitted line always
       passes through the origin. What is wrong?''',
      ['np.linalg.solve cannot solve this system', 'X has no column of ones, so there is no intercept term',
       'X.T should be X.T.T', 'y must be a matrix'],
      1, '''Without a column of ones the model is y = w x, a line through the origin.''',
      ('isl', 'Section 3.1'),
      code='''
        X = size[:, None]
        w = np.linalg.solve(X.T @ X, X.T @ y)
        '''),
    Q('multiple-answer', '''Which statements are true? (1) X @ w gives one prediction per row of X. (2) np.linalg.solve is
       preferred to computing an inverse. (3) A * B is the matrix product. (4) The transpose of an (n, d) matrix has shape
       (d, n).''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''A * B is the element-wise product; the matrix product is A @ B.''',
      ('numpy-linalg', 'numpy.linalg')),
])
