"""Writing Real Python, module 3: modelling data with classes, dataclasses, enums and type hints."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, Q, lesson, quiz

M = ('pc-m3', 'Modelling Data with Classes')

L5 = lesson(
    'pc-l5', 'Classes and Objects', 'pc-m3',
    objectives=[
        'Explain what classes add over dictionaries and functions, and write classes with an initialiser and methods',
        'Make objects work with built-in operations through special methods such as __repr__, __eq__ and __add__',
        'Protect an object\'s invariants with validation, properties and naming conventions',
        'Choose between inheritance and composition, and avoid the shared mutable class attribute trap',
    ],
    prerequisites=['Lessons 1 to 4 of this course', 'Python Foundations: functions and dictionaries'],
    references=[
        ('py-classes', 'Classes tutorial'),
        ('py-stdtypes-str', 'Special method names and built-in types'),
        ('pep-8', 'Naming conventions and designing for inheritance'),
        ('py-decimal', 'Decimal arithmetic for money'),
    ],
    blocks=[
        P('''Dictionaries carry most data in Python scripts, and for good reason: they are flexible, built in and easy to
           convert to and from JSON. Their flexibility is also their weakness. A dictionary accepts any key, so a typo
           creates a new field instead of an error; it cannot check that a loan's principal is positive; and the rules
           that belong to the data, such as how to compute a balance, end up scattered across the functions that use it.
           A class bundles data with the operations that keep it valid. This lesson shows when that is worth doing and
           how to do it well.'''),
        CODE('python', '''
            loan = {"id": "L-001", "client": "Aïcha mint Ahmed", "principal": 50000, "rate_percent": 12, "paid": 0}
            loan["payed"] = 10000          # a typo silently creates a new key
            print(loan["paid"], loan["payed"])
            ''', result='''
            0 10000
            ''', run=True),
        P('''The payment went into a new key, payed, and the paid field still says zero. Nothing failed, so nothing warned
           anyone. A class with a pay method makes this mistake impossible, because callers no longer write to fields
           directly; they ask the object to record a payment, and the object applies its rules.'''),
        H('Defining a class'),
        P('''A class is a template for objects. Calling the class creates a new object, an instance, and runs the special
           method __init__ to set up its attributes. Every method receives the instance as its first parameter, named self
           by convention, through which it reads and changes that instance's attributes. The example models a microloan
           of the kind offered by microfinance institutions across West Africa, with a flat fee expressed as a percentage
           of the principal. Amounts are whole ouguiyas held as integers: money should never be stored in floating-point
           numbers, which cannot represent most decimal fractions exactly.'''),
        CODE('python', '''
            class Loan:
                """A microloan with a flat fee, repaid in instalments."""

                def __init__(self, loan_id, client, principal, rate_percent):
                    if principal <= 0:
                        raise ValueError(f"principal must be positive, got {principal}")
                    self.loan_id = loan_id
                    self.client = client
                    self.principal = principal
                    self.rate_percent = rate_percent
                    self.payments = []

                def pay(self, amount):
                    if amount <= 0:
                        raise ValueError(f"payment must be positive, got {amount}")
                    self.payments.append(amount)

                def total_due(self):
                    return self.principal + self.principal * self.rate_percent // 100

                def balance(self):
                    return self.total_due() - sum(self.payments)

            loan = Loan("L-001", "Aïcha mint Ahmed", 50000, 12)
            loan.pay(10000)
            loan.pay(15000)
            print(loan.total_due(), loan.balance(), loan.payments)
            other = Loan("L-002", "Sidi ould Baba", 20000, 12)
            print(other.balance(), other.payments, type(other).__name__, isinstance(other, Loan))
            try:
                Loan("L-003", "Mariem", -500, 12)
            except ValueError as err:
                print(err)
            ''', result='''
            56000 31000 [10000, 15000]
            22400 [] Loan True
            principal must be positive, got -500
            ''', run=True, chain=True),
        P('''Each instance has its own attributes: the first loan has two payments and the second none. The rules live in one
           place. A loan cannot be created with a negative principal, a payment must be positive, and the balance is
           always computed the same way, so no caller can get it wrong. The validation in __init__ establishes what
           programmers call an invariant, a condition that is true for every object of the class throughout its life.
           Methods that change the object are responsible for preserving it.'''),
        F('\\text{balance} = P + \\left\\lfloor \\frac{P \\cdot r}{100} \\right\\rfloor - \\sum_{i} p_i',
          ('P', 'principal, in whole ouguiyas'),
          ('r', 'flat fee as a percentage of the principal'),
          ('p_i', 'the i-th payment'),
          ('\\lfloor\\cdot\\rfloor', 'rounding down to a whole ouguiya, which integer division // performs')),
        P('''The fee model is deliberately simple. Real microloans usually charge interest on a declining balance and quote an
           annual percentage rate, and the difference matters to borrowers: a flat fee of 12 percent on a loan repaid over
           six months costs far more, as an annual rate, than 12 percent. Modelling the real product correctly is the job
           of the business rules; the class's job is to keep those rules in one tested place.'''),
        H('Special methods'),
        P('''Methods whose names begin and end with double underscores, such as __init__, are special methods: Python calls
           them to implement built-in operations. Defining __repr__ controls how an object is shown in the interpreter, in
           lists and in logs; __str__ controls print; __eq__ defines ==; __lt__ defines < and therefore sorting; __add__
           defines +. Implementing a few of them makes a class feel like a built-in type. The example is a small value
           class for amounts of money in a given currency.'''),
        CODE('python', '''
            class Money:
                def __init__(self, amount, currency="MRU"):
                    self.amount = amount
                    self.currency = currency

                def __repr__(self):
                    return f"Money({self.amount!r}, {self.currency!r})"

                def __str__(self):
                    return f"{self.amount:,} {self.currency}"

                def __eq__(self, other):
                    if not isinstance(other, Money):
                        return NotImplemented
                    return (self.amount, self.currency) == (other.amount, other.currency)

                def __lt__(self, other):
                    if not isinstance(other, Money) or other.currency != self.currency:
                        return NotImplemented
                    return self.amount < other.amount

                def __add__(self, other):
                    if not isinstance(other, Money):
                        return NotImplemented
                    if other.currency != self.currency:
                        raise ValueError(f"cannot add {other.currency} to {self.currency}")
                    return Money(self.amount + other.amount, self.currency)

            a, b = Money(1500), Money(300)
            print(a + b, repr(a + b), a == Money(1500), a == 1500)
            print(sorted([a, b, Money(820)]))
            print(sum([a, b, Money(820)], Money(0)))
            try:
                Money(10, "UM") + a
            except ValueError as err:
                print(err)
            print("hashable:", Money.__hash__ is not None)
            ''', result='''
            1,800 MRU Money(1800, 'MRU') True False
            [Money(300, 'MRU'), Money(820, 'MRU'), Money(1500, 'MRU')]
            2,620 MRU
            cannot add MRU to UM
            hashable: False
            ''', run=True),
        P('''print uses __str__, while lists and the repr function use __repr__, which should show what the object is,
           ideally in a form that could recreate it. Comparing with a number returns False rather than raising an error:
           __eq__ returns the special value NotImplemented for types it does not understand, which tells Python to try the
           other operand and, failing that, to fall back on identity. sorted only needs __lt__, and sum works because
           __add__ is defined and a starting value of Money(0) is supplied. Adding old and new ouguiyas is refused,
           because combining currencies silently is exactly the kind of error that classes exist to prevent.'''),
        P('''The last line reveals a rule worth remembering: a class that defines __eq__ without __hash__ becomes unhashable,
           so its objects cannot be dictionary keys or set members. Python does this deliberately, because objects that
           compare equal must have equal hashes, and the default hash, based on identity, would break that promise. Value
           classes that should be hashable must also be immutable; the frozen dataclasses of the next lesson provide both
           with one argument.'''),
        H('Properties and encapsulation'),
        P('''Python has no private attributes. Instead, a leading underscore, as in _balance, is a convention meaning
           internal: not part of the public interface, and subject to change. Properties let a class expose an attribute
           that is computed or validated, while callers still use plain attribute syntax. A property without a setter is
           read-only; one with a setter can validate or normalise every assignment, including the one in __init__.'''),
        CODE('python', '''
            class Account:
                def __init__(self, owner, phone):
                    self.owner = owner
                    self.phone = phone          # goes through the setter below
                    self._balance = 0

                @property
                def balance(self):
                    return self._balance

                @property
                def phone(self):
                    return self._phone

                @phone.setter
                def phone(self, value):
                    digits = "".join(c for c in value if c.isdigit())
                    if digits.startswith("222") and len(digits) == 11:
                        digits = digits[3:]
                    if len(digits) != 8:
                        raise ValueError(f"invalid phone number: {value!r}")
                    self._phone = digits

                def deposit(self, amount):
                    if amount <= 0:
                        raise ValueError("deposit must be positive")
                    self._balance += amount

                def withdraw(self, amount):
                    if amount > self._balance:
                        raise ValueError(f"insufficient funds: balance {self._balance}, requested {amount}")
                    self._balance -= amount

            acct = Account("Fatimetou mint Baba", "+222 36 12 34 56")
            acct.deposit(5000)
            acct.withdraw(1200)
            print(acct.phone, acct.balance)
            for action in (lambda: setattr(acct, "balance", 10**6), lambda: acct.withdraw(10000),
                           lambda: setattr(acct, "phone", "12 34")):
                try:
                    action()
                except (AttributeError, ValueError) as err:
                    print(type(err).__name__, "|", err)
            ''', result='''
            36123456 3800
            AttributeError | property 'balance' of 'Account' object has no setter
            ValueError | insufficient funds: balance 3800, requested 10000
            ValueError | invalid phone number: '12 34'
            ''', run=True),
        P('''The balance can be read but not assigned: the only way to change it is through deposit and withdraw, which
           enforce the rule that an account cannot go below zero. The phone number is normalised on every assignment, so
           the stored value is always eight digits whatever spelling the caller used. Start with plain attributes, and
           turn one into a property later only when it needs a rule; because the syntax for the caller does not change,
           the switch does not break any code that uses the class.'''),
        H('Alternative constructors'),
        P('''Data rarely arrives in the shape __init__ expects. A CSV row is a dictionary of strings with stray spaces, an API
           returns nested JSON, a database returns tuples. Rather than making every caller convert the data, give the class
           an alternative constructor: a class method, marked with @classmethod, which receives the class itself as its
           first argument, conventionally named cls, and returns a new instance. A static method, marked with
           @staticmethod, receives neither the instance nor the class; it is a plain function that lives in the class
           because it belongs with it.'''),
        CODE('python', '''
            class Client:
                def __init__(self, client_id, name, phone):
                    self.client_id = client_id
                    self.name = name
                    self.phone = phone

                @classmethod
                def from_row(cls, row):
                    """Build a client from a CSV row of strings."""
                    return cls(row["id"].strip(), " ".join(row["name"].split()), cls.local_number(row["phone"]))

                @staticmethod
                def local_number(text):
                    digits = "".join(c for c in text if c.isdigit())
                    return digits[3:] if digits.startswith("222") and len(digits) == 11 else digits

                def __repr__(self):
                    return f"Client({self.client_id!r}, {self.name!r}, {self.phone!r})"

            print(Client.from_row({"id": " C-014 ", "name": "Mariem   mint Sidi", "phone": "+222 46 00 11 22"}))
            print(Client.local_number("36-12-34-56"))
            ''', result='''
            Client('C-014', 'Mariem mint Sidi', '46001122')
            36123456
            ''', run=True),
        P('''from_row knows the layout of the source file, so the rest of the program deals only with clean Client objects.
           Because it calls cls rather than Client, a subclass inherits a from_row that builds instances of the subclass.
           The standard library uses the same pattern: datetime.fromisoformat and dict.fromkeys are alternative
           constructors. A class can have several, one per source format, such as from_row, from_json and from_api, while
           __init__ stays simple and takes values that are already clean. Validation of the phone number itself, as in
           lesson 1, belongs in __init__ or a property, so that it applies however the object is built.'''),
        H('Class attributes and a classic trap'),
        P('''Attributes assigned in the class body, outside any method, belong to the class and are shared by all instances.
           That suits constants. It is a trap for mutable values such as lists and dictionaries, because every instance
           then shares one object, and a change through one instance appears in all of them.'''),
        CODE('python', '''
            class Branch:
                country = "Mauritania"          # class attribute: a shared constant, fine
                clients = []                    # mistake: one list shared by every branch

                def __init__(self, city):
                    self.city = city
                    self.staff = []             # correct: each branch gets its own list

            nouakchott, nouadhibou = Branch("Nouakchott"), Branch("Nouadhibou")
            nouakchott.clients.append("C-001")
            nouakchott.staff.append("Mariem")
            print(nouadhibou.clients, nouadhibou.staff, nouadhibou.country)
            print(nouakchott.clients is nouadhibou.clients)
            ''', result='''
            ['C-001'] [] Mauritania
            True
            ''', run=True),
        P('''Adding a client to the Nouakchott branch also added it to Nouadhibou, because both read the same list from the
           class. The staff lists, created in __init__, are separate. The same trap appears with default argument values:
           def add(item, items=[]) shares one list across all calls. Create mutable values inside __init__ or the function
           body, and use None as the default when an argument is optional.'''),
        H('Inheritance and composition'),
        P('''Inheritance creates a class that extends another: the subclass has every method of its base class and can add
           new ones or override existing ones, calling the base version through super(). It expresses an is-a relationship.
           A group loan, where several borrowers share responsibility, as in solidarity-group lending, is a loan with
           members. Composition instead builds an object from other objects, a has-a relationship: a portfolio has loans,
           but is not itself a loan or a list.'''),
        CODE('python', '''
            class GroupLoan(Loan):
                def __init__(self, loan_id, members, principal, rate_percent):
                    super().__init__(loan_id, ", ".join(members), principal, rate_percent)
                    self.members = list(members)

                def share(self):
                    return self.total_due() // len(self.members)

            class Portfolio:
                def __init__(self, loans):
                    self._loans = list(loans)

                def __len__(self):
                    return len(self._loans)

                def __iter__(self):
                    return iter(self._loans)

                def outstanding(self):
                    return sum(item.balance() for item in self._loans)

            group = GroupLoan("G-007", ["Mariem", "Khadijetou", "Vatma"], 90000, 12)
            group.pay(group.share())
            print(group.total_due(), group.share(), group.balance(), isinstance(group, Loan))
            portfolio = Portfolio([loan, other, group])
            print(len(portfolio), portfolio.outstanding(), [item.loan_id for item in portfolio])
            ''', result='''
            100800 33600 67200 True
            3 120600 ['L-001', 'L-002', 'G-007']
            ''', run=True, chain=True),
        P('''GroupLoan reuses all of Loan's rules, including validation and the balance calculation, and adds only what is
           new. Portfolio holds loans and implements __len__ and __iter__, so len and for loops work on it, without
           inheriting the dozens of list methods, such as sort and insert, that would let callers break its rules. Prefer
           composition by default. Deep inheritance hierarchies are hard to follow, because a method's behaviour depends on
           several classes, and changes to a base class ripple into every subclass. Use inheritance for genuine is-a
           relationships with shared behaviour, and keep hierarchies shallow.'''),
        H('When not to write a class'),
        P('''A class that has only __init__ and one other method is usually a function in disguise. A class with no methods
           at all is a record, better written as a dataclass or named tuple, which the next lesson covers. Classes earn
           their place when data and behaviour belong together, when invariants must be protected, or when many objects
           share a common interface. Data pipelines in particular are often clearest as a sequence of functions passing
           plain records; reach for a class when you notice the same group of values and the same rules travelling
           together through many functions. Refactoring a function into a class later is easy; removing a needless class
           that many modules depend on is not.'''),
        H('Common mistakes'),
        LIST(
            'Forgetting self, either as the first parameter or when reading an attribute inside a method.',
            'Putting mutable values in class attributes or default arguments, so that instances share them.',
            'Storing money in floating-point numbers instead of integers of the smallest unit or Decimal.',
            'Defining __eq__ and then using the objects as dictionary keys, which fails because they are unhashable.',
            'Building deep inheritance hierarchies where composition would be simpler.',
        ),
        EX('ex1', 'A wallet with rules',
           'Write a class that protects its balance.',
           '''Write a class Wallet with an owner and a balance starting at 0. deposit(amount) adds a positive amount and
              raises ValueError otherwise; spend(amount) raises ValueError("insufficient funds") if the amount exceeds the
              balance; __repr__ returns Wallet('<owner>', <balance>). Deposit 500, spend 120, print the wallet, then try
              to spend 1000 and print the error message.''',
           solution='''
            class Wallet:
                def __init__(self, owner):
                    self.owner = owner
                    self.balance = 0

                def deposit(self, amount):
                    if amount <= 0:
                        raise ValueError("deposit must be positive")
                    self.balance += amount

                def spend(self, amount):
                    if amount > self.balance:
                        raise ValueError("insufficient funds")
                    self.balance -= amount

                def __repr__(self):
                    return f"Wallet({self.owner!r}, {self.balance})"

            w = Wallet("Vatma")
            w.deposit(500)
            w.spend(120)
            print(w)
            try:
                w.spend(1000)
            except ValueError as err:
                print(err)
            ''',
           expected='''
            Wallet('Vatma', 380)
            insufficient funds
            ''',
           hint='Use !r inside the f-string so the owner is shown with quotes.',
           hints=['print falls back to __repr__ when a class defines no __str__.'],
           checks=['def __repr__', 'raise ValueError'],
           starter='''
            class Wallet:
                def __init__(self, owner):
                    pass
            ''',
           explanation='''All changes to the balance go through methods that check the rules. Because Wallet defines no
              __str__, print uses __repr__.'''),
        EX('ex2', 'Fix the shared list',
           'Find and fix a class attribute bug.',
           '''In the starter, two buses on different routes appear to share their stops. Fix the class so that each Route
              has its own list of stops, without changing the code that uses it. The output must be
              ['Ksar', 'Capitale'] and then ['PK7'].''',
           solution='''
            class Route:
                def __init__(self, number):
                    self.number = number
                    self.stops = []

                def add_stop(self, name):
                    self.stops.append(name)

            r1, r2 = Route(1), Route(2)
            r1.add_stop("Ksar")
            r1.add_stop("Capitale")
            r2.add_stop("PK7")
            print(r1.stops)
            print(r2.stops)
            ''',
           expected='''
            ['Ksar', 'Capitale']
            ['PK7']
            ''',
           hint='Where is the stops list created? How many lists exist?',
           hints=['Move the list into __init__ so each instance creates its own.'],
           checks=['self.stops = []'],
           starter='''
            class Route:
                stops = []

                def __init__(self, number):
                    self.number = number

                def add_stop(self, name):
                    self.stops.append(name)

            r1, r2 = Route(1), Route(2)
            r1.add_stop("Ksar")
            r1.add_stop("Capitale")
            r2.add_stop("PK7")
            print(r1.stops)
            print(r2.stops)
            ''',
           explanation='''With the list in the class body, both routes appended to the same list. Creating it in __init__
              gives each instance its own.'''),
        SUMMARY(
            'A class bundles data with the rules that keep it valid; __init__ establishes the invariants.',
            'Special methods such as __repr__, __eq__, __lt__ and __add__ make objects work with built-in operations.',
            'Defining __eq__ makes a class unhashable unless it also defines __hash__ and is immutable.',
            'Use a leading underscore for internals and properties for computed or validated attributes.',
            'Never share mutable class attributes; prefer composition to inheritance, and functions when no state is needed.',
        ),
    ])

L6 = lesson(
    'pc-l6', 'Dataclasses, Enums and Type Hints', 'pc-m3',
    objectives=[
        'Write records concisely with dataclasses, including defaults, validation, immutability and ordering',
        'Use enumerations for fixed sets of values instead of bare strings',
        'Annotate functions and classes with type hints and use a static checker to find errors before running code',
        'Choose between dictionaries, named tuples, dataclasses and full classes for a given job',
    ],
    prerequisites=['Lesson 5 of this course'],
    references=[
        ('py-dataclasses', 'dataclasses: decorator, field, replace, asdict'),
        ('py-typing', 'typing: type hints, Protocol, NamedTuple'),
        ('pep-484', 'Type hints'),
        ('py-enum', 'Enum and StrEnum'),
        ('pydantic-models', 'Models and validation'),
    ],
    blocks=[
        P('''Many classes in data code are records: a transaction, a rainfall reading, a parcel of land. They hold a fixed set
           of named fields, need a readable representation and equality, and have few methods. Writing __init__, __repr__
           and __eq__ by hand for each of them is tedious and error-prone. Dataclasses generate those methods from a list
           of annotated fields. Combined with enumerations for fixed sets of values and type hints checked by a static
           tool, they make data code shorter and catch whole categories of mistakes before the code runs.'''),
        H('Dataclasses'),
        P('''The dataclass decorator reads the class's annotated attributes and writes __init__, __repr__ and __eq__ for
           you. Each field has a name, a type annotation and optionally a default. Mutable defaults, such as a list, must
           use field(default_factory=list), which creates a new list for each instance, avoiding the shared-list trap of
           the previous lesson; the decorator refuses a plain [] default for exactly that reason.'''),
        CODE('python', '''
            from dataclasses import dataclass, field, asdict, replace, fields
            from datetime import date

            @dataclass
            class Transaction:
                tx_id: str
                district: str
                amount: int
                day: date
                tags: list[str] = field(default_factory=list)

            t = Transaction("T-001", "Ksar", 1500, date(2026, 3, 2))
            print(t)
            print(t == Transaction("T-001", "Ksar", 1500, date(2026, 3, 2)), asdict(t)["day"], [f.name for f in fields(t)])
            try:
                @dataclass
                class Bad:
                    tags: list[str] = []
            except ValueError as err:
                print(type(err).__name__, "|", str(err).split(";")[0])
            ''', result='''
            Transaction(tx_id='T-001', district='Ksar', amount=1500, day=datetime.date(2026, 3, 2), tags=[])
            True 2026-03-02 ['tx_id', 'district', 'amount', 'day', 'tags']
            ValueError | mutable default <class 'list'> for field tags is not allowed: use default_factory
            ''', run=True, chain=True),
        P('''Eleven lines give a class with a full initialiser, a readable representation and field-by-field equality. asdict
           converts an instance, recursively, into a dictionary ready for JSON or a DataFrame, and fields lists the
           fields for code that needs to inspect them. The type annotations are not checked at run time: Transaction("T-1",
           "Ksar", "lots", None) would be accepted. Checking types is the job of a static checker, shown later, or of
           explicit validation, shown next.'''),
        H('Validation, immutability and ordering'),
        P('''Three options cover most needs. A __post_init__ method runs after the generated __init__ and is the place for
           validation. frozen=True makes instances immutable: assigning to a field raises an error, and because equal
           objects can no longer change, the class also gets a __hash__, so instances can be set members and dictionary
           keys. order=True generates comparison methods that compare fields in order, like tuples. replace creates a
           modified copy, the standard way to change an immutable record.'''),
        CODE('python', '''
            @dataclass(frozen=True, order=True)
            class Reading:
                station: str
                day: date
                rain_mm: float

                def __post_init__(self):
                    if self.rain_mm < 0:
                        raise ValueError(f"{self.station} {self.day}: negative rainfall {self.rain_mm}")

            r = Reading("Kiffa", date(2026, 8, 14), 12.5)
            try:
                r.rain_mm = 0
            except AttributeError as err:
                print(type(err).__name__, "|", err)
            fixed = replace(r, rain_mm=13.0)
            print(fixed, r.rain_mm)
            readings = [Reading("Rosso", date(2026, 8, 1), 30.0), Reading("Kiffa", date(2026, 8, 20), 4.0),
                        Reading("Kiffa", date(2026, 8, 3), 0.0)]
            print([(x.station, x.day.day) for x in sorted(readings)], len({r, replace(r)}))
            try:
                Reading("Atar", date(2026, 8, 1), -2)
            except ValueError as err:
                print(err)
            ''', result='''
            FrozenInstanceError | cannot assign to field 'rain_mm'
            Reading(station='Kiffa', day=datetime.date(2026, 8, 14), rain_mm=13.0) 12.5
            [('Kiffa', 3), ('Kiffa', 20), ('Rosso', 1)] 1
            Atar 2026-08-01: negative rainfall -2
            ''', run=True, chain=True),
        P('''The frozen reading cannot be changed in place; replace returns a corrected copy and leaves the original intact,
           which is what an audit trail needs. Sorting uses the fields in declaration order, station first and then day,
           so field order is a design decision when order=True is used. A replaced copy with identical values is equal to
           the original and has the same hash, so the set contains one element. Validation in __post_init__ runs for every
           construction, including inside replace, so no invalid reading can exist.'''),
        TIP('''dataclass(slots=True) stores fields in fixed slots instead of a per-instance dictionary, which reduces memory
           use when millions of small objects are created and turns misspelled attribute assignments into errors.
           kw_only=True forces fields to be passed by name, which keeps calls readable when a record has many fields of
           the same type.'''),
        H('Validating data from outside'),
        P('''Annotations describe what a field should hold, but records built from files and APIs start as strings. A class
           method that converts and validates each field at the boundary turns any problem into one clear error that names
           the offending row, the same quarantine-friendly style as lesson 2. Inside the program, every Payment can then be
           trusted to hold an int and a date.'''),
        CODE('python', '''
            @dataclass(frozen=True)
            class Payment:
                tx_id: str
                amount: int
                day: date

                @classmethod
                def from_row(cls, row: dict[str, str]) -> "Payment":
                    try:
                        return cls(row["tx_id"].strip(), int(row["amount"]), date.fromisoformat(row["day"]))
                    except (KeyError, ValueError) as err:
                        raise ValueError(f"bad payment row {row}: {err}") from err

            print(Payment.from_row({"tx_id": "T-9", "amount": "820", "day": "2026-03-04"}))
            for bad in [{"tx_id": "T-10", "amount": "8,20", "day": "2026-03-04"},
                        {"tx_id": "T-11", "amount": "90", "day": "04/03/2026"}]:
                try:
                    Payment.from_row(bad)
                except ValueError as err:
                    print(err)
            ''', result='''
            Payment(tx_id='T-9', amount=820, day=datetime.date(2026, 3, 4))
            bad payment row {'tx_id': 'T-10', 'amount': '8,20', 'day': '2026-03-04'}: invalid literal for int() with base 10: '8,20'
            bad payment row {'tx_id': 'T-11', 'amount': '90', 'day': '04/03/2026'}: Invalid isoformat string: '04/03/2026'
            ''', run=True, chain=True),
        P('''The first row converts cleanly. The second fails because the amount uses a decimal comma, and the third because
           the date is written day first, as is common in Mauritania and France, instead of in the ISO form the code
           expects. Each error message carries the whole row, so a person can find and fix it. Deciding to accept day-first
           dates is a legitimate choice, but it must be explicit, with datetime.strptime and a stated format, never a
           guess. Libraries such as Pydantic automate this pattern: they read the type hints of a model class, convert
           incoming values to those types and report every validation error at once. They are widely used for API
           payloads and configuration, and the hand-written version above shows what they do underneath.'''),
        TIP('''The return annotation of from_row is written as the string "Payment" because the class name is not yet
           defined while its body is being executed. This is called a forward reference. Since Python 3.14, annotations are
           evaluated lazily, so the quotes are no longer required there, but they remain harmless and keep the code working
           on older versions.'''),
        H('Enumerations'),
        P('''Statuses, categories and modes are often stored as strings: "paid", "late", "pending". A typo such as "payed"
           is then a valid string that silently matches nothing. An Enum defines a fixed set of named members; converting
           a value that is not a member raises an error, and editors can autocomplete the members. Store the enum's value,
           a plain string or number, in files and databases, and convert at the boundary.'''),
        CODE('python', '''
            from enum import Enum

            class Status(Enum):
                PENDING = "pending"
                PAID = "paid"
                LATE = "late"

            print(Status("paid"), Status.PAID.value, Status.LATE.name, [s.value for s in Status])
            try:
                Status("payed")
            except ValueError as err:
                print(err)

            def overdue(statuses):
                return sum(1 for s in statuses if s is Status.LATE)

            loaded = [Status(text) for text in ["paid", "late", "pending", "late"]]
            print(overdue(loaded), Status.PAID == "paid")
            ''', result='''
            Status.PAID paid LATE ['pending', 'paid', 'late']
            'payed' is not a valid Status
            2 False
            ''', run=True, chain=True),
        P('''Converting at the boundary catches the misspelled status when the data is loaded, not weeks later when a report
           shows no paid loans. Inside the program, members are compared by identity with is. Note the last value: a plain
           Enum member is not equal to its value, so comparisons with raw strings fail, a common surprise. StrEnum, added
           in Python 3.11, creates members that are also strings, which is convenient when values pass constantly to and
           from text, at the cost of letting raw strings back in.'''),
        H('Type hints'),
        P('''Type hints annotate what a function expects and returns: def total(amounts: list[int]) -> int. Python itself
           ignores them at run time, apart from storing them, so they cost nothing and change nothing. Their value comes
           from tools. Editors use them for autocompletion and inline warnings, and static type checkers such as mypy read
           the whole program and report calls that do not match, before the code is ever run. The syntax covers built-in
           collections, list[str] and dict[str, int]; alternatives, int | None for a value that may be missing; and your
           own classes and dataclasses.'''),
        CODE('python', '''
            from dataclasses import dataclass


            @dataclass
            class Transaction:
                tx_id: str
                amount: int


            def total(amounts: list[int]) -> int:
                return sum(amounts)


            def parse_amount(text: str) -> int | None:
                digits = text.replace(" ", "")
                return int(digits) if digits.isdigit() else None


            print(total((1.5, 2.5)))
            t = Transaction("T-001", "1500")
            value = parse_amount("1 500")
            print(value + 1)
            ''', result='''
            4.0
            1501
            ''', run=True),
        P('''Python runs this file without complaint and prints 4.0 and 1501: the hints were ignored, a tuple of floats was
           summed, and a transaction was created with a string amount. Running mypy 2.5 on the same file locally, with
           python -m mypy hints.py, reports three problems instead, shown below. This output was produced by the tool, not
           in the browser; install mypy in your environment with python -m pip install mypy to reproduce it.'''),
        CODE('text', '''
            hints.py:19: error: Argument 1 to "total" has incompatible type "tuple[float, float]"; expected "list[int]"  [arg-type]
            hints.py:20: error: Argument 2 to "Transaction" has incompatible type "str"; expected "int"  [arg-type]
            hints.py:22: error: Unsupported operand types for + ("None" and "int")  [operator]
            hints.py:22: note: Left operand is of type "int | None"
            Found 3 errors in 1 file (checked 1 source file)
            '''),
        P('''The third error is the most valuable. parse_amount can return None, for text that is not a number, and the code
           adds 1 to its result without checking. Today's input happened to be valid, so the program worked; on the first
           invalid amount it would crash with a TypeError. The checker found the bug from the annotations alone, because
           int | None says the None case exists. Fixing it means handling the None case explicitly, after which the
           checker can confirm that the value is an int on the line that adds 1.'''),
        P('''Adopt hints gradually. Annotate function signatures first, especially public functions and those that return
           None in some cases; leave local variables to inference. Run the checker in your editor and in continuous
           integration, so that new code stays consistent. Hints are documentation that a machine can verify, which is
           why they are most useful precisely where code is shared between people.'''),
        H('Structural types with Protocol'),
        P('''Python has always used duck typing: a function that calls .balance() works with any object that has that method,
           whatever its class. Protocol lets type hints say exactly that. A protocol class lists the methods an object
           must have; any class with those methods matches, without inheriting from the protocol. This keeps unrelated
           classes, such as a loan and a savings account, independent while letting one function accept both.'''),
        CODE('python', '''
            from typing import Protocol

            class HasBalance(Protocol):
                def balance(self) -> int: ...

            @dataclass
            class Savings:
                owner: str
                deposits: list[int] = field(default_factory=list)

                def balance(self) -> int:
                    return sum(self.deposits)

            @dataclass
            class Microloan:
                owner: str
                due: int
                repaid: int = 0

                def balance(self) -> int:
                    return self.repaid - self.due

            def net_position(items: list[HasBalance]) -> int:
                return sum(item.balance() for item in items)

            print(net_position([Savings("Mariem", [2000, 3500]), Microloan("Mariem", 5600, 1400)]))
            ''', result='''
            1300
            ''', run=True, chain=True),
        P('''Savings and Microloan share no base class, yet both match HasBalance because each has a balance method returning
           an int, and the checker accepts the call. The savings balance is 5,500 and the loan, which still owes 4,200, is
           represented as a negative balance, giving a net position of 1,300.'''),
        H('Choosing a representation'),
        TABLE(['Representation', 'Best for', 'Watch out for'], [
            ['dict', 'data loaded from JSON, flexible or unknown keys', 'typos create keys; no validation'],
            ['NamedTuple', 'small immutable records that unpack like tuples', 'positional access invites mistakes'],
            ['dataclass', 'records with named fields, defaults and some validation', 'type hints are not enforced at run time'],
            ['full class', 'objects with behaviour and invariants to protect', 'more code; do not use for plain records'],
            ['TypedDict', 'type-checking dictionaries that must stay dictionaries, such as JSON payloads', 'checked only by static tools'],
        ]),
        CODE('python', '''
            from typing import NamedTuple

            class Point(NamedTuple):
                lat: float
                lon: float

            nouakchott = Point(18.08, -15.98)
            lat, lon = nouakchott
            print(nouakchott, lat, nouakchott._asdict())
            ''', result='''
            Point(lat=18.08, lon=-15.98) 18.08 {'lat': 18.08, 'lon': -15.98}
            ''', run=True),
        P('''A named tuple is immutable, hashable and unpacks like any tuple, which suits coordinates and other short records
           that are naturally positional. The coordinates are approximate and only illustrate the type. For tabular data
           with thousands of rows, none of these is the right tool: use a DataFrame, which stores columns efficiently and
           is covered in Data Analysis and Visualization.'''),
        H('Common mistakes'),
        LIST(
            'Assuming type hints are checked at run time; they are not, so validate inputs that come from outside.',
            'Using a mutable default in a dataclass instead of field(default_factory=...).',
            'Comparing a plain Enum member with a raw string, which is always False.',
            'Relying on order=True without thinking about the order of the fields.',
            'Writing a full class with hand-written __init__ and __repr__ for what is only a record.',
        ),
        EX('ex1', 'A validated, sortable record',
           'Write a frozen, ordered dataclass with validation.',
           '''Write a frozen, ordered dataclass Parcel with fields area_ha (float) and owner (str), in that order. In
              __post_init__, raise ValueError("area must be positive") if area_ha is not positive. Sort the parcels in the
              starter list and print the owners in order, then try to create Parcel(0, "Test") and print the error
              message.''',
           solution='''
            from dataclasses import dataclass

            @dataclass(frozen=True, order=True)
            class Parcel:
                area_ha: float
                owner: str

                def __post_init__(self):
                    if self.area_ha <= 0:
                        raise ValueError("area must be positive")

            parcels = [Parcel(2.5, "Moussa"), Parcel(0.8, "Aminata"), Parcel(1.2, "Oumar")]
            print([p.owner for p in sorted(parcels)])
            try:
                Parcel(0, "Test")
            except ValueError as err:
                print(err)
            ''',
           expected='''
            ['Aminata', 'Oumar', 'Moussa']
            area must be positive
            ''',
           hint='@dataclass(frozen=True, order=True) generates the comparison methods.',
           hints=['order=True compares fields in declaration order, so area_ha must come first.'],
           checks=['frozen=True', 'order=True', '__post_init__'],
           starter='''
            from dataclasses import dataclass
            ''',
           explanation='''Because area_ha is the first field, sorting orders parcels by area. __post_init__ runs on every
              construction, so a parcel with zero area cannot be created.'''),
        EX('ex2', 'Statuses as an enumeration',
           'Convert raw strings to Enum members at the boundary and count them.',
           '''Define an Enum Status with members PAID = "paid" and LATE = "late". Convert each string in the starter list to
              a Status; collect the strings that are not valid statuses in a list rejected. Print the number of LATE
              members and the rejected list.''',
           solution='''
            from enum import Enum

            class Status(Enum):
                PAID = "paid"
                LATE = "late"

            raw = ["paid", "late", "Late", "late", "payed"]
            statuses, rejected = [], []
            for text in raw:
                try:
                    statuses.append(Status(text))
                except ValueError:
                    rejected.append(text)
            print(sum(1 for s in statuses if s is Status.LATE), rejected)
            ''',
           expected='''
            2 ['Late', 'payed']
            ''',
           hint='Status("late") returns Status.LATE; an invalid value raises ValueError.',
           hints=['Values are case-sensitive, so "Late" is rejected.'],
           checks=['class Status(Enum)', 'except ValueError'],
           starter='''
            from enum import Enum

            raw = ["paid", "late", "Late", "late", "payed"]
            ''',
           explanation='''Two values are rejected, one by case and one by spelling. Whether to accept "Late" after
              lower-casing is a data rule to decide and document; the enum guarantees that only decided values get in.'''),
        SUMMARY(
            'Dataclasses generate __init__, __repr__ and __eq__ from annotated fields; use default_factory for mutable defaults.',
            'frozen=True gives immutable, hashable records; order=True sorts by fields in order; replace makes modified copies.',
            'Validate in __post_init__, because annotations are not enforced at run time.',
            'Use Enum for fixed sets of values, converting at the boundary and comparing members with is.',
            'Type hints plus a static checker such as mypy find bugs, such as unhandled None, before the code runs.',
        ),
    ])

LESSONS = [L5, L6]

QUIZ = quiz('pc-m3-quiz', 'Module 3 quiz: Modelling data with classes', 'pc-m3', difficulty='Intermediate', minutes=10,
            questions=[
    Q('code-output', 'What does this class attribute example print?',
      ["['x'] ['x']", "['x'] []", "[] ['x']", '[] []'], 0,
      '''items is a class attribute, so both instances share the same list.''',
      ('py-classes', 'Class and instance variables'),
      code='''
        class Box:
            items = []

        a, b = Box(), Box()
        a.items.append("x")
        print(a.items, b.items)
        '''),
    Q('mcq', 'Which special method does print(obj) use when a class defines both __str__ and __repr__?',
      ['__str__', '__repr__', '__format__ only', 'Neither; it prints the address'], 0,
      '''print uses str(), which calls __str__; containers and repr() use __repr__.''',
      ('py-classes', 'Special methods')),
    Q('true-false', 'True or false: a class that defines __eq__ but not __hash__ can still be used as a dictionary key.',
      ['True', 'False'], 1,
      '''Defining __eq__ sets __hash__ to None, making instances unhashable.''',
      ('py-classes', 'Special methods')),
    Q('mcq', 'Why should __eq__ return NotImplemented for an unsupported type rather than False or raising an error?',
      ['It is faster', 'It lets Python try the other operand and fall back to identity', 'It makes the class hashable', 'It is required by dataclasses'], 1,
      '''NotImplemented signals that this method cannot decide, so Python tries the reflected operation.''',
      ('py-classes', 'Special methods')),
    Q('scenario', 'A portfolio class needs len() and for loops, but callers must not be able to insert or sort loans. What design fits?',
      ['Subclass list', 'Composition: hold a list internally and implement __len__ and __iter__', 'A global list', 'A dictionary of loans'], 1,
      '''Inheriting from list would expose every list method; composition exposes only what you choose.''',
      ('py-classes', 'Inheritance')),
    Q('find-the-bug', 'This dataclass definition fails when the class is created. Why?',
      ['Dataclasses cannot hold lists', 'A mutable default list is refused; use field(default_factory=list)', 'Type hints must use typing.List', 'The class needs __init__'], 1,
      '''The decorator refuses a shared mutable default to prevent the shared-list trap.''',
      ('py-dataclasses', 'Mutable default values'),
      code='''
        from dataclasses import dataclass

        @dataclass
        class Route:
            stops: list[str] = []
        '''),
    Q('code-output', 'What happens when this frozen dataclass is modified?',
      ['FrozenInstanceError', '5', '0', 'None'], 0,
      '''Assigning to a field of a frozen dataclass raises FrozenInstanceError, a subclass of AttributeError.''',
      ('py-dataclasses', 'Frozen instances'),
      code='''
        from dataclasses import dataclass, FrozenInstanceError

        @dataclass(frozen=True)
        class P:
            x: int

        p = P(0)
        try:
            p.x = 5
            print(p.x)
        except FrozenInstanceError:
            print("FrozenInstanceError")
        '''),
    Q('mcq', 'What does Python do with type hints when a program runs?',
      ['Checks every call and raises TypeError on a mismatch', 'Stores them but does not enforce them', 'Converts arguments to the hinted type', 'Removes them before running'], 1,
      '''Static checkers and editors use hints; the interpreter does not enforce them.''',
      ('pep-484', 'Rationale and goals')),
    Q('scenario', 'mypy reports: Unsupported operand types for + ("None" and "int"). What is the most likely problem?',
      ['mypy is misconfigured', 'A function annotated as returning int | None is used without handling the None case', 'Integers cannot be added', 'The file needs a main function'], 1,
      '''Handle the None case explicitly before using the value as an int.''',
      ('py-typing', 'Union types')),
    Q('multiple-answer', '''Which statements about Enum are true? (1) Status("payed") raises ValueError if no member has that
       value. (2) A plain Enum member equals its value, so Status.PAID == "paid". (3) Members are compared with is.
       (4) Store the member's value in files and convert at the boundary.''',
      ['1, 3 and 4', '1 and 2', '2 and 4', 'All four'], 0,
      '''A plain Enum member is not equal to its raw value; StrEnum members are.''',
      ('py-enum', 'Enum basics and StrEnum')),
])
