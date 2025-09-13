import mysql.connector
import time

# Connect to the ecommerce DB
connection = mysql.connector.connect(
    user="root",
    password="",
    host="localhost",
    database="ecommerce"
)
cursor = connection.cursor(buffered=True)

# List of deliberately slow queries
queries = {
    # Q1: Date filtering with YEAR()
    "Q1": "SELECT order_id, user_id, order_date, total_amount FROM orders WHERE YEAR(order_date) = 2020;",

    # Q2: Subquery with IN
    "Q2": """
        SELECT name, email
        FROM users
        WHERE user_id IN (SELECT user_id FROM orders WHERE total_amount > 1000);
    """,

    # Q3: LIKE with leading wildcard
    "Q3": "SELECT product_id, product_name, price FROM products WHERE product_name LIKE '%laptop%';",

    # Q4: Aggregation with GROUP BY
    "Q4": "SELECT user_id, COUNT(*) AS order_count FROM orders GROUP BY user_id ORDER BY order_count DESC;",

    # Q5: Join with cartesian product style
    "Q5": """
        SELECT u.name, o.order_id, o.total_amount
        FROM users u, orders o
        WHERE u.country = 'USA';
    """,

    # Q6: Filtering with multiple columns
    "Q6": "SELECT user_id, name, email FROM users WHERE country = 'USA' AND state = 'CA';"
}

def run_query(label, query, repeat=3):
    """Execute a query multiple times and calculate average execution time"""
    times = []
    for i in range(repeat):
        start = time.time()
        cursor.execute(query)
        cursor.fetchall()  # force fetch
        end = time.time()
        elapsed = (end - start) * 1000  # ms
        times.append(elapsed)
    avg = sum(times) / len(times)
    print(f"{label}: {avg:.2f} ms (runs: {['%.2f' % t for t in times]})")
    return avg

def baseline_testing():
    """Run baseline performance tests"""
    print("="*60)
    print("BASELINE PERFORMANCE TESTING")
    print("="*60)

    baseline_results = {}
    for label, query in queries.items():
        print(f"\n{label} - Running baseline test...")
        avg_time = run_query(f"Baseline {label}", query)
        baseline_results[label] = avg_time

    return baseline_results

def create_optimizations():
    """Create indexes and query optimizations"""
    print("\n" + "="*60)
    print("CREATING OPTIMIZATIONS")
    print("="*60)

    # TODO: Add your optimization strategies here

    # Example index creation:
    # cursor.execute("CREATE INDEX idx_name ON table_name(column_name)")
    # connection.commit()
    # print("✓ Created index on table_name(column_name)")
    pass

def optimized_testing():
    """Run tests after optimizations"""
    print("\n" + "="*60)
    print("OPTIMIZED PERFORMANCE TESTING")
    print("="*60)

    # TODO: Define your optimized queries here
    optimized_queries = {
        "Q1": "SELECT order_id, user_id, order_date, total_amount FROM orders WHERE YEAR(order_date) = 2020;",  # Replace with optimized version
        "Q2": "",  # This one might already be optimal
        # Add other optimized queries...
    }

    optimized_results = {}
    for label, query in optimized_queries.items():
        print(f"\n{label} - Running optimized test...")
        avg_time = run_query(f"Optimized {label}", query)
        optimized_results[label] = avg_time

    return optimized_results

def generate_report(baseline_results, optimized_results):
    """Generate performance comparison report"""
    print("\n" + "="*80)
    print("PERFORMANCE OPTIMIZATION REPORT")
    print("="*80)

    print(f"\n{'Query':<8} {'Baseline (ms)':<15} {'Optimized (ms)':<15} {'Improvement'}")
    print("-" * 60)

    for label in baseline_results:
        baseline = baseline_results[label]
        optimized = optimized_results.get(label, baseline)

        if optimized > 0:
            improvement = baseline / optimized
            improvement_str = f"{improvement:.1f}x faster" if improvement > 1 else "No improvement"
        else:
            improvement_str = "N/A"

        print(f"{label:<8} {baseline:<15.2f} {optimized:<15.2f} {improvement_str}")


def main():
    """Main execution function"""
    print("Testing slow queries on ecommerce DB...")

    try:
        # Step 1: Run baseline tests
        baseline_results = baseline_testing()

        # Step 2: Create optimizations (indexes, query rewrites)
        create_optimizations()

        # Step 3: Run optimized tests
        optimized_results = optimized_testing()

        # Step 4: Generate comparison report
        generate_report(baseline_results, optimized_results)

    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    main()

# TODO: Your tasks for this exercise:
#
# 1. ANALYSIS PHASE:
#    - Run the baseline tests and record the performance
#    - Use EXPLAIN to understand why each query is slow
#    - Identify the specific bottlenecks (full table scans, missing indexes, etc.)
#
# 2. OPTIMIZATION PHASE:
#    - Rewrite queries where necessary
#    - Create appropriate indexes for the slow queries if required
#    - Consider why some queries might be harder to optimize
#
# 3. TESTING PHASE:
#    - Run the optimized versions and measure improvements
#    - Verify that EXPLAIN shows better execution plans
#    - Document which optimizations were most effective
#
# 4. ANALYSIS QUESTIONS TO CONSIDER:
#    - Which query showed the biggest improvement and why?
#    - What makes Q4 difficult to optimize?
#    - Why is Q6 problematic from a design perspective?
#    - How do indexes help with different types of operations (WHERE, ORDER BY, GROUP BY)?
#
# Remember: The goal is to understand WHY optimizations work, not just to make queries faster!