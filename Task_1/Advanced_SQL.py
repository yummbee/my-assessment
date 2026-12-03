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
The database will be reset when grading each section. Any changes made to the database in the previous `SQL` section can be ignored.
Each question in this section is isolated unless it is stated that questions are linked.
Remember to clean your data

"""


def question_1():
    """
    Make use of a JOIN to find the `AverageIncome` per `CustomerClass`
    """

    qry = """
    SELECT c.CustomerClass, AVG(cu.Income) AS AverageIncome
    FROM (SELECT DISTINCT * FROM credit) c
    JOIN (SELECT DISTINCT * FROM customers) cu
        ON c.CustomerID = cu.CustomerID
    GROUP BY c.CustomerClass
    ORDER BY MIN(c.CreditScore) DESC
    """

    return qry


def question_2():
    """
    Make use of a JOIN to return a breakdown of the number of 'RejectedApplications' per 'Province'.
    Ensure consistent use of either the abbreviated or full version of each province, matching the format found in the customer table.
    """

    qry = """
    SELECT
        CASE cu.Region
            WHEN 'EasternCape' THEN 'EC'
            WHEN 'WesternCape' THEN 'WC'
            WHEN 'NorthernCape' THEN 'NC'
            WHEN 'KwaZulu-Natal' THEN 'KZN'
            WHEN 'Gauteng' THEN 'GT'
            WHEN 'Mpumalanga' THEN 'MP'
            WHEN 'Limpopo' THEN 'LP'
            WHEN 'FreeState' THEN 'FS'
            WHEN 'NorthWest' THEN 'NW'
            ELSE cu.Region
        END AS Province,
        COUNT(*) AS RejectedApplications
    FROM (SELECT DISTINCT * FROM customers) cu
    JOIN (SELECT DISTINCT * FROM loans) l
        ON cu.CustomerID = l.CustomerID
    WHERE l.ApprovalStatus = 'Rejected'
    GROUP BY Province
    ORDER BY Province
"""

    return qry


def question_3():
    """
    Making use of the `INSERT` function, create a new table called `financing` which will include the following columns:
    `CustomerID`,`Income`,`LoanAmount`,`LoanTerm`,`InterestRate`,`ApprovalStatus` and `CreditScore`

    Do not return the new table, just create it.
    """

    qry = """
    CREATE TABLE financing (
        CustomerID     INTEGER,
        Income         INTEGER,
        LoanAmount     INTEGER,
        LoanTerm       INTEGER,
        InterestRate   REAL,
        ApprovalStatus TEXT,
        CreditScore    INTEGER
    );

    INSERT INTO financing
    SELECT cu.CustomerID, cu.Income, l.LoanAmount, l.LoanTerm, l.InterestRate, l.ApprovalStatus, cr.CreditScore
    FROM (SELECT DISTINCT * FROM customers) cu
    JOIN (SELECT DISTINCT * FROM loans)  l  ON cu.CustomerID = l.CustomerID
    JOIN (SELECT DISTINCT * FROM credit) cr ON cu.CustomerID = cr.CustomerID;
"""

    return qry


# Question 4 and 5 are linked


def question_4():
    """
    Using a `CROSS JOIN` and the `months` table, create a new table called `timeline` that sumarises Repayments per customer per month.
    Columns should be: `CustomerID`, `MonthName`, `NumberOfRepayments`, `AmountTotal`.
    Repayments should only occur between 6am and 6pm London Time.
    Null values to be filled with 0.

    Hint: there should be 12x CustomerID = 1.
    """

    qry = """

    CREATE TABLE timeline AS
    WITH london_repayments AS (
        -- Convert local repayment times to London time (Europe/London handles GMT/BST)
        SELECT
            CustomerID,
            Amount,
            timezone('Europe/London', timezone(TimeZone, RepaymentDate)) AS LondonTime
        FROM repayments
    ),
    monthly_repayments AS (
        -- Keep repayments between 06:00 and 18:00 London time - summarise per customer per month
        SELECT
            CustomerID,
            month(LondonTime)          AS MonthID,
            COUNT(*)                   AS NumberOfRepayments,
            CAST(SUM(Amount) AS BIGINT) AS AmountTotal
        FROM london_repayments
        WHERE hour(LondonTime) >= 6
          AND hour(LondonTime) < 18
        GROUP BY CustomerID, month(LondonTime)
    )
    -- Customer x month grid ensures 12 rows per customer - months without repayments filled with 0
    SELECT
        cu.CustomerID,
        m.MonthName,
        COALESCE(r.NumberOfRepayments, 0) AS NumberOfRepayments,
        COALESCE(r.AmountTotal, 0)        AS AmountTotal
    FROM (SELECT DISTINCT CustomerID FROM customers) cu
    CROSS JOIN months m
    LEFT JOIN monthly_repayments r
        ON  r.CustomerID = cu.CustomerID
        AND r.MonthID    = m.MonthID
    ORDER BY cu.CustomerID, m.MonthID
"""

    return qry


def question_5():
    """
    Make use of conditional aggregation to pivot the `timeline` table such that the columns are as follows:
    `CustomerID`, `JanuaryRepayments`, `JanuaryTotal`,...,`DecemberRepayments`, `DecemberTotal`,...etc
    MonthRepayments columns (e.g JanuaryRepayments) should be integers

    Hint: there should be 1x CustomerID = 1
    """

    qry = """
    -- Pivot timeline to one row per customer - for each month, conditionally sum
    -- that month's repayment count (cast to INTEGER) and total amount
    SELECT
        CustomerID,
        CAST(SUM(CASE WHEN MonthName = 'January' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS JanuaryRepayments,
        SUM(CASE WHEN MonthName = 'January' THEN AmountTotal ELSE 0 END) AS JanuaryTotal,
        CAST(SUM(CASE WHEN MonthName = 'February' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS FebruaryRepayments,
        SUM(CASE WHEN MonthName = 'February' THEN AmountTotal ELSE 0 END) AS FebruaryTotal,
        CAST(SUM(CASE WHEN MonthName = 'March' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS MarchRepayments,
        SUM(CASE WHEN MonthName = 'March' THEN AmountTotal ELSE 0 END) AS MarchTotal,
        CAST(SUM(CASE WHEN MonthName = 'April' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS AprilRepayments,
        SUM(CASE WHEN MonthName = 'April' THEN AmountTotal ELSE 0 END) AS AprilTotal,
        CAST(SUM(CASE WHEN MonthName = 'May' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS MayRepayments,
        SUM(CASE WHEN MonthName = 'May' THEN AmountTotal ELSE 0 END) AS MayTotal,
        CAST(SUM(CASE WHEN MonthName = 'June' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS JuneRepayments,
        SUM(CASE WHEN MonthName = 'June' THEN AmountTotal ELSE 0 END) AS JuneTotal,
        CAST(SUM(CASE WHEN MonthName = 'July' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS JulyRepayments,
        SUM(CASE WHEN MonthName = 'July' THEN AmountTotal ELSE 0 END) AS JulyTotal,
        CAST(SUM(CASE WHEN MonthName = 'August' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS AugustRepayments,
        SUM(CASE WHEN MonthName = 'August' THEN AmountTotal ELSE 0 END) AS AugustTotal,
        CAST(SUM(CASE WHEN MonthName = 'September' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS SeptemberRepayments,
        SUM(CASE WHEN MonthName = 'September' THEN AmountTotal ELSE 0 END) AS SeptemberTotal,
        CAST(SUM(CASE WHEN MonthName = 'October' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS OctoberRepayments,
        SUM(CASE WHEN MonthName = 'October' THEN AmountTotal ELSE 0 END) AS OctoberTotal,
        CAST(SUM(CASE WHEN MonthName = 'November' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS NovemberRepayments,
        SUM(CASE WHEN MonthName = 'November' THEN AmountTotal ELSE 0 END) AS NovemberTotal,
        CAST(SUM(CASE WHEN MonthName = 'December' THEN NumberOfRepayments ELSE 0 END) AS INTEGER) AS DecemberRepayments,
        SUM(CASE WHEN MonthName = 'December' THEN AmountTotal ELSE 0 END) AS DecemberTotal
    FROM timeline
    GROUP BY CustomerID
    ORDER BY CustomerID
"""

    return qry


# QUESTION 6 and 7 are linked, Do not be concerned with timezones or repayment times for these question.


def question_6():
    """
    The `customers` table was created by merging two separate tables: one containing data for male customers and the other for female customers.
    Due to an error, the data in the age columns were misaligned in both original tables, resulting in a shift of two places upwards in
    relation to the corresponding CustomerID.

    Create a table called `corrected_customers` with columns: `CustomerID`, `Age`, `CorrectedAge`, `Gender`
    Utilize a window function to correct this mistake in the new `CorrectedAge` column.
    Null values can be input manually - i.e. values that overflow should loop to the top of each gender.

    Also return a result set for this table (ie SELECT * FROM corrected_customers)
    """

    # Ages were shifted up two rows within each gender, so LAG(Age, 2) recovers the true age.
    # The first two rows per gender wrap around to take the last two ages of that gender.
    qry = """
    CREATE TABLE corrected_customers AS
    WITH ordered AS (
        SELECT
            CustomerID,
            Age,
            Gender,
            ROW_NUMBER() OVER w           AS RowNum,
            LAG(Age, 2) OVER w            AS LaggedAge,
            NTH_VALUE(Age, 1) OVER w_desc AS LastAge,
            NTH_VALUE(Age, 2) OVER w_desc AS SecondLastAge
        FROM (SELECT DISTINCT * FROM customers)
        WINDOW
            w      AS (PARTITION BY Gender ORDER BY CustomerID),
            w_desc AS (PARTITION BY Gender ORDER BY CustomerID DESC
                       ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)
    )
    SELECT
        CustomerID,
        Age,
        CASE RowNum
            WHEN 1 THEN SecondLastAge
            WHEN 2 THEN LastAge
            ELSE LaggedAge
        END AS CorrectedAge,
        Gender
    FROM ordered
    ORDER BY CustomerID;

    SELECT * FROM corrected_customers ORDER BY CustomerID
    """

    return qry


def question_7():
    """
    Create a column in corrected_customers called 'AgeCategory' that categorizes customers by age.
    Age categories should be as follows:
        - `Teen`: CorrectedAge < 20
        - `Young Adult`: 20 <= CorrectedAge < 30
        - `Adult`: 30 <= CorrectedAge < 60
        - `Pensioner`: CorrectedAge >= 60

    Make use of a windows function to assign a rank to each customer based on the total number of repayments per age group. Add this into a "Rank" column.
    The ranking should not skip numbers in the sequence, even when there are ties, i.e. 1,2,2,2,3,4 not 1,2,2,2,5,6
    Customers with no repayments should be included as 0 in the result.

    Return columns: `CustomerID`, `Age`, `CorrectedAge`, `Gender`, `AgeCategory`, `Rank`
    """

    # Add and populate AgeCategory, then DENSE_RANK customers by repayment count within
    # each category (LEFT JOIN keeps customers with no repayments as 0)
    qry = """
    ALTER TABLE corrected_customers ADD COLUMN AgeCategory VARCHAR;

    UPDATE corrected_customers
    SET AgeCategory = CASE
        WHEN CorrectedAge < 20 THEN 'Teen'
        WHEN CorrectedAge < 30 THEN 'Young Adult'
        WHEN CorrectedAge < 60 THEN 'Adult'
        ELSE 'Pensioner'
    END;

    WITH repayment_counts AS (
        SELECT CustomerID, COUNT(*) AS NumberOfRepayments
        FROM repayments
        GROUP BY CustomerID
    )
    SELECT
        cc.CustomerID,
        cc.Age,
        cc.CorrectedAge,
        cc.Gender,
        cc.AgeCategory,
        DENSE_RANK() OVER (
            PARTITION BY cc.AgeCategory
            ORDER BY COALESCE(rc.NumberOfRepayments, 0) DESC
        ) AS Rank
    FROM corrected_customers cc
    LEFT JOIN repayment_counts rc
        ON cc.CustomerID = rc.CustomerID
    ORDER BY cc.AgeCategory, Rank, cc.CustomerID
    """

    return qry
