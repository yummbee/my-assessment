"""
The database loan.db consists of 5 tables:
   1. customers - table containing customer data
   2. loans - table containing loan data pertaining to customers
   3. credit - table containing credit and creditscore data pertaining to customers
   4. repayments - table containing loan repayment data pertaining to customers
   5. months - table containing month name and month ID data

You are required to make use of your knowledge in SQL to query the database object (saved as loan.db) and return the requested information.
Simply fill in the vacant space wrapped in triple quotes per question (each function represents a question)


NOTE:
Each question in this section is isolated, for example, you do not need to consider how Q5 may affect Q4.
Remember to clean your data.

"""


def question_1():
    """
    Find the name, surname and customer ids for all the duplicated customer ids in the customers dataset.
    Return the `Name`, `Surname` and `CustomerID`
    """

    # Count occurrences of each CustomerID with a window function and keep IDs appearing more than once
    qry = """
        SELECT DISTINCT Name, Surname, CustomerID
        FROM (
            SELECT Name, Surname, CustomerID,
                COUNT(*) OVER (PARTITION BY CustomerID) AS id_count
            FROM customers
        )
        WHERE id_count > 1
        ORDER BY CustomerID
    """

    return qry


def question_2():
    """
    Return the `Name`, `Surname` and `Income` of all female customers in the dataset in descending order of income
    """
    # De-duplicate customers, then filter on gender and order by income
    qry = """
    SELECT Name, Surname, Income
    FROM (SELECT DISTINCT * FROM customers)
    WHERE Gender = 'Female'
    ORDER BY Income DESC
    """

    return qry


def question_3():
    """
    Calculate the percentage of approved loans by LoanTerm, with the result displayed as a percentage out of 100.
    ie 50 not 0.5
    There is only 1 loan per customer ID.
    """
    # De-duplicate loans, then calculate the percentage of approved loans per loan term
    qry = """
    SELECT LoanTerm,
           SUM(CASE WHEN ApprovalStatus = 'Approved' THEN 1 ELSE 0 END) * 100.0
               / COUNT(*) AS PercentageApproved
    FROM (SELECT DISTINCT * FROM loans)
    GROUP BY LoanTerm
    ORDER BY LoanTerm
    """

    return qry


def question_4():
    """
    Return a breakdown of the number of customers per CustomerClass in the credit data
    Return columns `CustomerClass` and `Count`
    """

    # Count customers per class on de-duplicated credit data, ordered best to worst class (A+, A, B)
    qry = """
    SELECT CustomerClass, COUNT(*) AS Count
    FROM (SELECT DISTINCT * FROM credit)
    GROUP BY CustomerClass
    ORDER BY MIN(CreditScore) DESC
    """

    return qry


def question_5():
    """
    Make use of the UPDATE function to amend/fix the following: Customers with a CreditScore between and including 600 to 650 must be classified as CustomerClass C.
    """

    # Update the credit data to classify customers with a CreditScore between 600 and 650 as CustomerClass C
    qry = """
    UPDATE credit
    SET CustomerClass = 'C'
    WHERE CreditScore BETWEEN 600 AND 650
    """

    return qry
