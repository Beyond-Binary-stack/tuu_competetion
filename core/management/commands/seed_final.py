from django.core.cache import cache
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from core.management.commands.seed import expected_output
from core.models import Problem, TestCase


def problem(slug, title, level, lesson, statement, inputs, outputs, tests, solution, hint):
    return dict(slug=slug, title=title, level=level, lesson=lesson,
                statement=statement, input_format=inputs, output_format=outputs,
                tests=tests, solution=solution, hint=hint, starter="")


PROBLEMS = [
    problem("final-name-badge", "Name Badge", "medium", "Strings",
            "<p>Read three words, one per line:</p><ol><li>First name.</li><li>Last name.</li><li>Department name.</li></ol><p>Print the first letter of each name in CAPITAL letters, with a dot between them. Then print the department in small letters.</p><p>Example: ahmed, hassan, COMPUTING gives A.H and computing. Each input has at least one letter and contains letters only.</p>",
            "Three lines: first name, last name, department.",
            "Two lines: Initials: A.H then Department: computing (using the given values).",
            ["ahmed\nhassan\nCOMPUTING", "Mona\nAli\nScience", "a\nb\nIT", "OMAR\nKHALED\nBusiness", "sara\nmostafa\nART"],
            'first = input().upper()\nlast = input().upper()\ndepartment = input().lower()\nprint("Initials:", first[0] + "." + last[0])\nprint("Department:", department)\n',
            "Use .upper(), .lower() and [0]."),
    problem("final-wallet", "Wallet Balance", "medium", "Assignment Operators",
            "<p>Read four whole numbers, one per line:</p><ol><li>Your starting balance.</li><li>Money to add.</li><li>Money to spend.</li><li>The minimum balance.</li></ol><p>Add the money, then subtract the spending. Print the new balance.</p><ul><li>If the new balance is less than the minimum, print <code>Low balance</code>.</li><li>Otherwise, print <code>Balance OK</code>.</li></ul><p>The four inputs are 0 or more. The new balance can be negative.</p>",
            "Four lines: balance, deposit, purchase, minimum.",
            "Two lines: Balance: &lt;balance&gt; then Low balance or Balance OK.",
            ["100\n50\n80\n50", "100\n0\n50\n50", "0\n0\n10\n0", "0\n0\n0\n0", "200\n25\n200\n30"],
            'balance = int(input())\ndeposit = int(input())\npurchase = int(input())\nminimum = int(input())\nbalance += deposit\nbalance -= purchase\nprint("Balance:", balance)\nif balance < minimum:\n    print("Low balance")\nelse:\n    print("Balance OK")\n',
            "Update the balance before checking the minimum."),
    problem("final-delivery", "Delivery Charge", "medium", "Decisions",
            "<p>Read the order price, then the delivery area: <code>local</code> (near) or <code>remote</code> (far).</p><p>Find the delivery cost:</p><ul><li>local: cost is 20. If the order price is 300 or more, cost is 0.</li><li>remote: cost is 50. If the order price is 500 or more, cost is 25.</li></ul><p>Print the delivery cost, then the total payment.</p><p><b>Payment = order price + delivery cost.</b> The order price is a whole number, 0 or more.</p>",
            "Line 1: order price (whole number). Line 2: local or remote.",
            "Line 1: Delivery: &lt;delivery cost&gt;. Line 2: Payment: &lt;order price + delivery cost&gt;.",
            ["299\nlocal", "300\nlocal", "499\nremote", "500\nremote", "0\nlocal", "800\nremote"],
            'subtotal = int(input())\nzone = input()\nif zone == "local":\n    if subtotal >= 300:\n        charge = 0\n    else:\n        charge = 20\nelse:\n    if subtotal >= 500:\n        charge = 25\n    else:\n        charge = 50\nprint("Delivery:", charge)\nprint("Payment:", subtotal + charge)\n',
            "Choose the zone first, then check its spending threshold."),
    problem("final-water", "Water Usage", "medium", "Type Conversion & Arithmetic",
            "<p>Read how many units of water were used. This is a whole number, 0 or more.</p><p>Calculate the cost:</p><ul><li>The first 10 units cost 3 per unit.</li><li>Each extra unit costs 5.</li></ul><p>Print the total bill.</p><p>Example: 14 units cost (10 x 3) + (4 x 5) = 50. Do not charge 5 for all 14 units.</p>",
            "One line: units used.", "One line: Bill: &lt;cost&gt;.",
            ["14", "0", "1", "10", "11", "100"],
            'units = int(input())\nif units <= 10:\n    bill = units * 3\nelse:\n    bill = 30 + (units - 10) * 5\nprint("Bill:", bill)\n',
            "Only the units above 10 use the higher rate."),
    problem("final-temperature", "Temperature Report", "medium", "Loops",
            "<p>Read <code>n</code>: the number of temperatures. Then read n temperatures, one per line. Temperatures can have decimal values.</p><p>Count each group:</p><ul><li>Cold: less than 0.</li><li>Normal: from 0 to 30, including both 0 and 30.</li><li>Hot: more than 30.</li></ul><p>Print the three counts. n is a whole number from 0 to 100. If n is 0, all counts are 0.</p>",
            "First line: n. Then n lines: temperatures (numbers).",
            "Three lines: Cold: &lt;count&gt;, Normal: &lt;count&gt;, Hot: &lt;count&gt;.",
            ["5\n-2\n0\n30\n31\n15", "0", "3\n-1\n-2\n-3", "2\n30\n30.5", "3\n0\n15\n30"],
            'n = int(input())\ncold = 0\nnormal = 0\nhot = 0\nfor i in range(n):\n    temperature = float(input())\n    if temperature < 0:\n        cold += 1\n    elif temperature <= 30:\n        normal += 1\n    else:\n        hot += 1\nprint("Cold:", cold)\nprint("Normal:", normal)\nprint("Hot:", hot)\n',
            "Use three counters and one if/elif/else inside the loop."),
    problem("final-savings", "Savings Target", "medium", "Loops",
            "<p>You want to save money. Read three whole numbers, one per line:</p><ol><li>The target: how much money you want.</li><li>Your starting balance.</li><li>The money you add each day.</li></ol><p>Add the daily amount until your balance is equal to or greater than the target. Print the number of days and the final balance.</p><p>If you already have enough money, the answer is 0 days. The target and starting balance are 0 or more. The daily amount is greater than 0. You will need no more than 1000 days.</p>",
            "Three lines: target, balance, daily saving.",
            "Two lines: Days: &lt;days&gt; then Balance: &lt;final balance&gt;.",
            ["100\n20\n30", "100\n100\n5", "10\n20\n2", "1\n0\n1", "100\n0\n30"],
            'target = int(input())\nbalance = int(input())\ndaily = int(input())\ndays = 0\nwhile balance < target:\n    balance += daily\n    days += 1\nprint("Days:", days)\nprint("Balance:", balance)\n',
            "Keep saving while the balance is below the target."),
    problem("final-candidates", "Candidate Selection", "medium", "Comparison & Logical Operators",
            "<p>Read <code>n</code>: the number of students. For each student, read two numbers on separate lines:</p><ol><li>Exam score.</li><li>Attendance percentage.</li></ol><p>Accept a student only when BOTH rules are true:</p><ul><li>Score is 70 or more.</li><li>Attendance is 80 or more.</li></ul><p>Count accepted students and rejected students. Print accepted students as <code>Qualified</code> and the others as <code>Rejected</code>.</p><p>n is a whole number from 0 to 100. Scores and attendance are from 0 to 100 and can have decimal values.</p>",
            "First line: n. Then two lines per candidate: score and attendance.",
            "Two lines: Qualified: &lt;count&gt; then Rejected: &lt;count&gt;.",
            ["3\n70\n80\n69\n100\n100\n79", "0", "1\n70\n80", "2\n0\n0\n100\n100", "1\n80\n79.5"],
            'n = int(input())\nqualified = 0\nfor i in range(n):\n    score = float(input())\n    attendance = float(input())\n    if score >= 70 and attendance >= 80:\n        qualified += 1\nprint("Qualified:", qualified)\nprint("Rejected:", n - qualified)\n',
            "Both requirements must be true."),
    problem("final-highest-offer", "Highest Offer", "medium", "Loops",
            "<p>Read <code>n</code>: the number of offers. Then read n prices, one per line.</p><p>Print:</p><ol><li>The largest price.</li><li>How many times that price appears.</li></ol><p>Example: 10, 30, 20, 30, 5 gives largest price 30 and count 2.</p><p>n is a whole number from 1 to 100. Every price is a whole number greater than 0.</p>",
            "First line: n. Then n lines: offers.",
            "Two lines: Highest: &lt;offer&gt; then Count: &lt;occurrences&gt;.",
            ["5\n10\n30\n20\n30\n5", "1\n7", "3\n8\n8\n8", "4\n9\n7\n5\n1", "4\n1\n2\n2\n3"],
            'n = int(input())\nhighest = 0\ncount = 0\nfor i in range(n):\n    offer = int(input())\n    if offer > highest:\n        highest = offer\n        count = 1\n    elif offer == highest:\n        count += 1\nprint("Highest:", highest)\nprint("Count:", count)\n',
            "Reset the count when a new highest offer appears."),
    problem("final-word-search", "Word Search", "medium", "Strings",
            "<p>Read a word to search for. Then read <code>n</code>: the number of words to check. Read those n words, one per line.</p><p>Count how many are the same as the search word. Treat CAPITAL and small letters as the same.</p><p>Example: if the search word is Python, then python and PYTHON both match. The word Pythonista does not match.</p><p>Print the match count. All words contain letters only and have at least one letter. n is a whole number from 0 to 100.</p>",
            "First line: target. Second line: n. Then n lines: words.",
            "One line: Matches: &lt;count&gt;.",
            ["Python\n4\npython\nJAVA\nPYTHON\nPython", "a\n0", "Test\n2\ntesting\ntest", "Hi\n3\nHI\nhi\nHi", "cat\n2\ndog\nbird"],
            'target = input().lower()\nn = int(input())\ncount = 0\nfor i in range(n):\n    word = input().lower()\n    if word == target:\n        count += 1\nprint("Matches:", count)\n',
            "Convert both sides to the same letter case."),
    problem("final-seat-booking", "Seat Booking", "medium", "Nested Conditions",
            "<p>Read the number of free seats. Then read <code>n</code>: the number of booking requests.</p><p>For each request, read how many seats the person wants:</p><ul><li>If the number is 0 or negative, print <code>Invalid</code>.</li><li>If there are not enough free seats, print <code>Rejected</code>.</li><li>Otherwise, print <code>Booked</code> and subtract the booked seats.</li></ul><p>Do not change the free seats for Invalid or Rejected requests. Process requests in input order. At the end, print how many seats are left.</p><p>All inputs are whole numbers. Starting seats and n are from 0 to 100.</p>",
            "First line: seats. Second line: n. Then n lines: requests.",
            "One message per request, then Remaining: &lt;seats&gt;.",
            ["5\n4\n2\n4\n0\n3", "0\n2\n1\n0", "10\n0", "3\n3\n-1\n3\n1", "5\n2\n5\n1"],
            'seats = int(input())\nn = int(input())\nfor i in range(n):\n    request = int(input())\n    if request <= 0:\n        print("Invalid")\n    elif request > seats:\n        print("Rejected")\n    else:\n        seats -= request\n        print("Booked")\nprint("Remaining:", seats)\n',
            "Check validity before checking available seats."),
    problem("final-match", "Match Scoreboard", "hard", "Mix",
            "<p>Two teams, A and B, play n rounds. Read n, then read A's score and B's score for each round, on separate lines.</p><p>Give points after each round:</p><ul><li>The team with the higher score gets 3 points. The other gets 0.</li><li>If the scores are equal, each team gets 1 point.</li></ul><p>Also add all scores for each team. Points and scores are different totals.</p><p>Choose the overall winner in this order:</p><ol><li>The team with more points wins.</li><li>If points are equal, the team with the higher total score wins.</li><li>If both totals are equal, the result is Draw.</li></ol><p>Print both point totals, both score totals, and the winner. n is a whole number from 0 to 100. Scores are whole numbers, 0 or more. With 0 rounds, all totals are 0 and the result is Draw.</p>",
            "First line: n. Then two lines per round: score A, score B.",
            "Five lines: A points: &lt;points&gt;, B points: &lt;points&gt;, A score: &lt;total&gt;, B score: &lt;total&gt;, then Winner: A or Winner: B or Winner: Draw.",
            ["2\n3\n1\n0\n1", "0", "1\n2\n2", "1\n0\n3", "2\n1\n0\n0\n1", "3\n1\n0\n1\n0\n0\n9"],
            'n = int(input())\na_points = 0\nb_points = 0\na_total = 0\nb_total = 0\nfor i in range(n):\n    a = int(input())\n    b = int(input())\n    a_total += a\n    b_total += b\n    if a > b:\n        a_points += 3\n    elif b > a:\n        b_points += 3\n    else:\n        a_points += 1\n        b_points += 1\nif a_points > b_points:\n    winner = "A"\nelif b_points > a_points:\n    winner = "B"\nelif a_total > b_total:\n    winner = "A"\nelif b_total > a_total:\n    winner = "B"\nelse:\n    winner = "Draw"\nprint("A points:", a_points)\nprint("B points:", b_points)\nprint("A score:", a_total)\nprint("B score:", b_total)\nprint("Winner:", winner)\n',
            "Track points and score totals separately. Compare points first."),
    problem("final-cash-machine", "Cash Machine", "hard", "Mix",
            "<p>Read your starting balance, then <code>n</code>: the number of money operations.</p><p>For each operation, read a word, then an amount on the next line:</p><ul><li><code>deposit</code>: add the amount and print <code>Done</code>.</li><li><code>withdraw</code>: if you have enough money, subtract the amount and print <code>Done</code>.</li><li>If you cannot withdraw the amount, print <code>Insufficient</code>. Do not change the balance.</li></ul><p>At the end, print:</p><ol><li>The final balance.</li><li>The number of failed withdrawals.</li><li>The highest balance at any time, including the starting balance.</li></ol><p>All numbers are whole numbers. Starting balance is 0 or more, amounts are greater than 0, and n is from 0 to 100. Operations are only deposit or withdraw.</p>",
            "First line: balance. Second line: n. Then command and amount on separate lines for each command.",
            "One message per command, then Balance: &lt;balance&gt;, Failed: &lt;count&gt;, Highest: &lt;highest balance&gt; on separate lines.",
            ["100\n4\nwithdraw\n150\ndeposit\n80\nwithdraw\n180\ndeposit\n20", "0\n0", "50\n2\nwithdraw\n50\nwithdraw\n1", "10\n2\ndeposit\n10\ndeposit\n20", "100\n1\nwithdraw\n1"],
            'balance = int(input())\nn = int(input())\nhighest = balance\nfailed = 0\nfor i in range(n):\n    command = input()\n    amount = int(input())\n    if command == "deposit":\n        balance += amount\n        print("Done")\n    elif amount <= balance:\n        balance -= amount\n        print("Done")\n    else:\n        failed += 1\n        print("Insufficient")\n    if balance > highest:\n        highest = balance\nprint("Balance:", balance)\nprint("Failed:", failed)\nprint("Highest:", highest)\n',
            "A failed withdrawal must not change the balance."),
    problem("final-winning-streak", "Winning Streak", "hard", "Loops",
            "<p>Read <code>n</code>: the number of games. Then read n results, one per line: <code>win</code> or <code>loss</code>.</p><p>Find the longest run of wins with no loss between them.</p><p>Print:</p><ol><li>How many wins are in that run.</li><li>The game number where the run starts. The first game is number 1.</li></ol><ul><li>If two runs have the same longest length, choose the first one.</li><li>If there are no wins, print 0 for both answers.</li></ul><p>Example: win, win, loss, win gives length 2 and start 1. n is a whole number from 0 to 100.</p>",
            "First line: n. Then n lines: win or loss.",
            "Two lines: Longest: &lt;length&gt; then Start: &lt;position&gt;.",
            ["7\nloss\nwin\nwin\nloss\nwin\nwin\nwin", "0", "2\nloss\nloss", "3\nwin\nwin\nwin", "5\nwin\nwin\nloss\nwin\nwin", "1\nwin"],
            'n = int(input())\ncurrent = 0\nlongest = 0\nstart = 0\nfor i in range(1, n + 1):\n    result = input()\n    if result == "win":\n        current += 1\n        if current > longest:\n            longest = current\n            start = i - current + 1\n    else:\n        current = 0\nprint("Longest:", longest)\nprint("Start:", start)\n',
            "Reset the current streak on a loss. Update the best only for a strictly longer streak."),
    problem("final-quality", "Quality Inspection", "hard", "Mix",
            "<p>A factory checks item weights. Read <code>n</code>: the number of items. Then read weights, one per line. Weights can have decimal values.</p><ul><li>A weight from 95 to 105 is accepted, including 95 and 105.</li><li>Any other weight is rejected.</li></ul><p>Stop as soon as you reject 3 items in a row, with no accepted item between them. An accepted item breaks this run of rejections. Otherwise, stop after checking all n items.</p><p>Print:</p><ol><li>How many items you checked.</li><li>How many were accepted.</li><li>How many were rejected in total.</li><li><code>Status: Stop</code> if you stopped because of 3 rejections in a row. Otherwise, <code>Status: Complete</code>.</li></ol><p>Do not check any remaining items after stopping. There may still be unused weights in the input. n is a whole number from 0 to 100.</p>",
            "First line: n. Then n lines: weights (numbers).",
            "Four lines: Checked: &lt;count&gt;, Accepted: &lt;count&gt;, Rejected: &lt;count&gt;, then Status: Stop or Status: Complete.",
            ["6\n90\n100\n90\n110\n80\n100", "0", "3\n95\n100\n105", "3\n94\n106\n0", "5\n0\n0\n100\n0\n0", "4\n0\n0\n0\n100"],
            'n = int(input())\nchecked = 0\naccepted = 0\nrejected = 0\nstreak = 0\nfor i in range(n):\n    weight = float(input())\n    checked += 1\n    if weight >= 95 and weight <= 105:\n        accepted += 1\n        streak = 0\n    else:\n        rejected += 1\n        streak += 1\n    if streak == 3:\n        break\nprint("Checked:", checked)\nprint("Accepted:", accepted)\nprint("Rejected:", rejected)\nif streak == 3:\n    print("Status: Stop")\nelse:\n    print("Status: Complete")\n',
            "Track all rejections separately from consecutive rejections. Use break to stop early."),
    problem("final-stock", "Stock Orders", "hard", "Mix",
            "<p>A shop sells one product. Read four whole numbers, one per line:</p><ol><li>Stock: how many items the shop has.</li><li>The price of one item.</li><li>The minimum order size for a discount.</li><li>n: the number of orders.</li></ol><p>Then read the number of items wanted in each order, one order per line. Process orders in input order.</p><ul><li>If an order needs more items than the stock, print <code>Rejected</code>. Do not change stock or money.</li><li>Otherwise, subtract the items from stock. Cost = number of items x price.</li><li>If this order reaches the minimum size for a discount, reduce its cost by 10%.</li><li>Print <code>Charge:</code> followed by the cost of each accepted order.</li></ul><p>At the end, print the stock left, the number of accepted orders, and the total money from accepted orders.</p><p>The discount is checked for each order separately. All inputs are whole numbers. Stock is 0 or more. Price, discount minimum and order sizes are greater than 0. n is from 0 to 100.</p>",
            "Four initial lines: stock, unit price, bulk threshold, n. Then n lines: one order quantity per line.",
            "For each order: Rejected or Charge: &lt;cost&gt;. Then three lines: Stock: &lt;remaining&gt;, Accepted: &lt;count&gt;, Revenue: &lt;total&gt;.",
            ["10\n20\n3\n4\n2\n3\n6\n5", "0\n10\n2\n1\n1", "5\n10\n5\n1\n5", "5\n10\n2\n0", "4\n15\n2\n3\n5\n2\n2", "3\n7\n1\n1\n1"],
            'stock = int(input())\nprice = int(input())\nthreshold = int(input())\nn = int(input())\naccepted = 0\nrevenue = 0\nfor i in range(n):\n    quantity = int(input())\n    if quantity > stock:\n        print("Rejected")\n    else:\n        stock -= quantity\n        charge = quantity * price\n        if quantity >= threshold:\n            charge -= charge * 0.10\n        revenue += charge\n        accepted += 1\n        print("Charge:", charge)\nprint("Stock:", stock)\nprint("Accepted:", accepted)\nprint("Revenue:", revenue)\n',
            "Check stock before calculating a charge. Count only accepted orders."),
]


class Command(BaseCommand):
    help = "Load the final round: 10 medium and 5 hard problems (replaces existing problems)."

    def add_arguments(self, parser):
        parser.add_argument("--check", action="store_true", help="Validate solutions without changing the database.")

    def handle(self, *args, **opts):
        if (len(PROBLEMS) != 15 or sum(p["level"] == "medium" for p in PROBLEMS) != 10
                or sum(p["level"] == "hard" for p in PROBLEMS) != 5):
            raise CommandError("Expected 10 medium and 5 hard problems.")
        if len({p["slug"] for p in PROBLEMS}) != len(PROBLEMS):
            raise CommandError("Duplicate problem slug.")
        prepared = []
        for p in PROBLEMS:
            outputs = [expected_output(p["solution"], text) for text in p["tests"]]
            prepared.append((p, outputs))
            self.stdout.write(f"Validated {p['title']}: {len(outputs)} cases")
        if opts["check"]:
            self.stdout.write(self.style.SUCCESS("All solutions passed; database unchanged."))
            return
        with transaction.atomic():
            levels = {}
            for seq, (p, outputs) in enumerate(prepared, 1):
                defaults = {k: v for k, v in p.items() if k not in ("slug", "starter", "tests", "solution")}
                levels[p["level"]] = levels.get(p["level"], 0) + 1
                defaults.update(seq=seq, order=levels[p["level"]], starter_code=p["starter"])
                obj, _ = Problem.objects.update_or_create(slug=p["slug"], defaults=defaults)
                obj.tests.all().delete()
                for index, (text, output) in enumerate(zip(p["tests"], outputs)):
                    TestCase.objects.create(problem=obj, input_text=text, expected_output=output,
                                            is_sample=index == 0, order=index)
            Problem.objects.exclude(slug__in=[p["slug"] for p in PROBLEMS]).delete()
        cache.delete("group_stats")
        self.stdout.write(self.style.SUCCESS("Final round loaded. Groups and contest clock unchanged."))
