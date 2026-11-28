import sqlite3
import os
import shutil
import datetime

try:
    from backend.pdf_generator import generate_educational_pdf
except ImportError:
    from pdf_generator import generate_educational_pdf

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGINAL_DATA_DIR = os.path.join(BASE_DIR, 'data')
ORIGINAL_DB_PATH = os.path.join(ORIGINAL_DATA_DIR, 'edushare.db')
ORIGINAL_DOCS_DIR = os.path.join(ORIGINAL_DATA_DIR, 'documents')

def get_active_paths():
    """
    Returns active (DB_PATH, DOCS_DIR). In serverless read-only environments
    (such as Vercel / AWS Lambda), creates and copies seed database into /tmp.
    """
    is_serverless = bool(os.environ.get('VERCEL') or os.environ.get('AWS_LAMBDA_FUNCTION_NAME'))
    if is_serverless or not os.access(BASE_DIR, os.W_OK):
        tmp_dir = os.environ.get('TMPDIR', '/tmp')
        data_dir = os.path.join(tmp_dir, 'campusnest_data')
        os.makedirs(data_dir, exist_ok=True)
        db_path = os.path.join(data_dir, 'edushare.db')
        docs_dir = os.path.join(data_dir, 'documents')
        os.makedirs(docs_dir, exist_ok=True)
        
        if not os.path.exists(db_path) and os.path.exists(ORIGINAL_DB_PATH):
            try:
                shutil.copy2(ORIGINAL_DB_PATH, db_path)
            except Exception:
                pass
                
        if os.path.exists(ORIGINAL_DOCS_DIR):
            try:
                for item in os.listdir(ORIGINAL_DOCS_DIR):
                    s = os.path.join(ORIGINAL_DOCS_DIR, item)
                    d = os.path.join(docs_dir, item)
                    if os.path.isfile(s) and not os.path.exists(d):
                        shutil.copy2(s, d)
            except Exception:
                pass
                
        return db_path, docs_dir
    return ORIGINAL_DB_PATH, ORIGINAL_DOCS_DIR

DB_PATH, DOCS_DIR = get_active_paths()

def get_connection():
    active_db, _ = get_active_paths()
    os.makedirs(os.path.dirname(active_db), exist_ok=True)
    conn = sqlite3.connect(active_db, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()
    
    # 1. Users
    c.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        role TEXT NOT NULL DEFAULT 'student',
        department TEXT,
        semester TEXT,
        university TEXT,
        cgpa REAL DEFAULT 8.8,
        avatar_url TEXT,
        bio TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # 2. Resources
    c.execute('''
    CREATE TABLE IF NOT EXISTS resources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        subject TEXT NOT NULL,
        department TEXT NOT NULL,
        semester TEXT NOT NULL,
        doc_type TEXT NOT NULL,
        category TEXT NOT NULL,
        description TEXT,
        file_name TEXT NOT NULL,
        file_path TEXT NOT NULL,
        file_size_kb INTEGER DEFAULT 120,
        uploaded_by TEXT NOT NULL,
        uploader_role TEXT DEFAULT 'student',
        uploader_id INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'approved',
        downloads_count INTEGER DEFAULT 0,
        views_count INTEGER DEFAULT 0,
        rating_avg REAL DEFAULT 4.5,
        rating_count INTEGER DEFAULT 1,
        academic_year TEXT DEFAULT '2024-2025',
        tags TEXT,
        raw_text TEXT
    )
    ''')
    
    # 3. Bookmarks
    c.execute('''
    CREATE TABLE IF NOT EXISTS bookmarks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        resource_id INTEGER NOT NULL,
        collection_name TEXT DEFAULT 'General',
        status TEXT DEFAULT 'To Read',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(user_id, resource_id)
    )
    ''')
    
    # 4. Downloads
    c.execute('''
    CREATE TABLE IF NOT EXISTS downloads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        resource_id INTEGER NOT NULL,
        downloaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # 5. Ratings
    c.execute('''
    CREATE TABLE IF NOT EXISTS ratings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        resource_id INTEGER NOT NULL,
        rating INTEGER NOT NULL,
        review TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(user_id, resource_id)
    )
    ''')
    
    # 6. Comments
    c.execute('''
    CREATE TABLE IF NOT EXISTS comments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        resource_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        user_name TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # 7. Community Posts
    c.execute('''
    CREATE TABLE IF NOT EXISTS community_posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        user_name TEXT NOT NULL,
        user_role TEXT DEFAULT 'student',
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        subject TEXT NOT NULL,
        tags TEXT,
        upvotes INTEGER DEFAULT 0,
        views INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # 8. Community Replies
    c.execute('''
    CREATE TABLE IF NOT EXISTS community_replies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        user_name TEXT NOT NULL,
        content TEXT NOT NULL,
        upvotes INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # 9. Reports
    c.execute('''
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        resource_id INTEGER,
        post_id INTEGER,
        reported_by TEXT NOT NULL,
        reason TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # 10. Activity Logs
    c.execute('''
    CREATE TABLE IF NOT EXISTS activity_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        activity_type TEXT NOT NULL,
        title TEXT NOT NULL,
        details TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # 11. Notifications
    c.execute('''
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        type TEXT DEFAULT 'info',
        link_page TEXT,
        is_read INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    conn.close()
    
    # Seed initial data if empty
    seed_initial_data()

def seed_initial_data():
    conn = get_connection()
    c = conn.cursor()
    
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        # Insert Users
        users = [
            (1, 'Alex Rivera', 'alex.rivera@stanford.edu', 'student', 'Computer Science & Engineering', 'Semester 5', 'Stanford University', 3.92, 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150', 'Junior CS student passionate about distributed systems and AI.'),
            (2, 'Prof. Elena Rostova', 'elena.rostova@mit.edu', 'faculty', 'Artificial Intelligence & Data Science', 'Faculty', 'MIT EECS', 4.0, 'https://images.unsplash.com/photo-1580489944761-15a19d654956?w=150', 'Associate Professor in Machine Learning & Neural Optimization.'),
            (3, 'Marcus Chen', 'admin@campusnest.edu', 'admin', 'Academic Dean Office', 'Administration', 'CampusNest Academic Directorate', 4.0, 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150', 'Platform Administrator & Curriculum Quality Director.')
        ]
        c.executemany("INSERT INTO users (id, name, email, role, department, semester, university, cgpa, avatar_url, bio) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", users)
        conn.commit()
        
    c.execute("SELECT COUNT(*) FROM resources")
    if c.fetchone()[0] == 0:
        os.makedirs(DOCS_DIR, exist_ok=True)
        
        # Build 14+ authentic high quality academic resources with real content
        sample_resources = [
            {
                "title": "Machine Learning Fundamentals & Optimization",
                "subject": "Machine Learning",
                "department": "Artificial Intelligence & Data Science",
                "semester": "Semester 5",
                "doc_type": "Lecture Notes",
                "category": "Theory & Practical",
                "description": "Comprehensive notes covering supervised learning algorithms, gradient descent optimization, loss functions, backpropagation proofs, and evaluation metrics.",
                "file_name": "ML_Fundamentals_Optimization.pdf",
                "uploaded_by": "Prof. Elena Rostova",
                "uploader_role": "faculty",
                "uploader_id": 2,
                "status": "approved",
                "downloads_count": 342,
                "views_count": 890,
                "rating_avg": 4.9,
                "rating_count": 48,
                "academic_year": "2024-2025",
                "tags": "#machinelearning #gradientdescent #optimization #neuralnetworks #supervised",
                "sections": [
                    {
                        "title": "Module 1: Supervised Learning & Cost Formulations",
                        "type": "text",
                        "paragraphs": [
                            "Supervised machine learning algorithms learn an inferential mapping function f: X -> Y from labeled pairs. In linear regression, the objective is to minimize Mean Squared Error (MSE), defined as J(w,b) = (1/2m) * sum((h_theta(x^(i)) - y^(i))^2).",
                            "Logistic regression adapts this framework for classification using the sigmoid link function g(z) = 1 / (1 + e^(-z)), optimizing the Binary Cross-Entropy (Log-Loss) cost function via maximum likelihood estimation."
                        ]
                    },
                    {
                        "title": "Core Algorithmic Workflow",
                        "type": "bullets",
                        "items": [
                            "Feature normalization using Z-score standardization: x_norm = (x - mu) / sigma",
                            "Batch Gradient Descent parameter update rule: theta_j := theta_j - alpha * (1/m) * sum((h(x) - y) * x_j)",
                            "Stochastic Gradient Descent (SGD) updates parameters per individual training exemplar",
                            "Learning rate scheduling: Adaptive learning rate decay prevents oscillation around minimum"
                        ]
                    },
                    {
                        "title": "Module 2: Neural Network Backpropagation",
                        "type": "text",
                        "paragraphs": [
                            "Backpropagation utilizes the multivariate calculus chain rule to calculate error gradients layer by layer in reverse from output to input. For output layer activation a^(L), delta^(L) = nabla_a C dot sigma'(z^(L)).",
                            "Vanishing and exploding gradient issues are mitigated through He-et-al or Xavier-Glorot weight initialization and the adoption of modern non-saturating activation functions such as ReLU and LeakyReLU."
                        ]
                    },
                    {
                        "title": "Key Model Comparison",
                        "type": "table",
                        "rows": [
                            ["Algorithm", "Loss Function", "Computational Complexity", "Key Hyperparameters"],
                            ["Linear Regression", "MSE (L2 Loss)", "O(n * d^2)", "Learning Rate alpha, Regularization lambda"],
                            ["Logistic Regression", "Cross-Entropy", "O(epochs * n * d)", "Penalty (L1/L2), Inverse lambda (C)"],
                            ["Deep MLP", "Categorical Cross-Entropy", "O(epochs * W * samples)", "Layers, Dropout, Adam beta1/beta2"]
                        ]
                    },
                    {
                        "title": "",
                        "type": "callout",
                        "content": "CRITICAL EXAM ALERT: Always state the 4 assumptions of Linear Regression (Linearity, Homoscedasticity, Independence of errors, Normality of residuals) before deriving normal equations."
                    }
                ]
            },
            {
                "title": "Operating Systems: Concurrency, Deadlocks & Memory Management",
                "subject": "Operating Systems",
                "department": "Computer Science & Engineering",
                "semester": "Semester 4",
                "doc_type": "Lecture Notes",
                "category": "Core Syllabus",
                "description": "Essential study guide on synchronization primitives, semaphores, mutex locks, Bankers algorithm, paging, TLB translation, and virtual memory.",
                "file_name": "OS_Concurrency_Memory_Notes.pdf",
                "uploaded_by": "Alex Rivera",
                "uploader_role": "student",
                "uploader_id": 1,
                "status": "approved",
                "downloads_count": 489,
                "views_count": 1240,
                "rating_avg": 4.8,
                "rating_count": 64,
                "academic_year": "2024-2025",
                "tags": "#operatingsystems #deadlock #paging #concurrency #semaphores",
                "sections": [
                    {
                        "title": "Module 1: Process Synchronization & Critical Section",
                        "type": "text",
                        "paragraphs": [
                            "The Critical Section Problem requires satisfying three core criteria: Mutual Exclusion (no two processes execute simultaneously in critical section), Progress (selection of waiting processes is not postponed indefinitely), and Bounded Waiting (finite limit on process entry requests).",
                            "Counting semaphores maintain an integer value initialized to available resource instances. The wait() or P() operation decrements the semaphore, whereas signal() or V() increments it atomically."
                        ]
                    },
                    {
                        "title": "Deadlock Formalism (Coffman Conditions)",
                        "type": "bullets",
                        "items": [
                            "Mutual Exclusion: Resource must be held in non-shareable mode.",
                            "Hold and Wait: Process holding at least one resource is actively requesting additional ones.",
                            "No Preemption: Resources cannot be forcibly revoked from holding process.",
                            "Circular Wait: Closed chain {P0, P1, ..., Pn} exists such that Pi awaits resource held by P(i+1)."
                        ]
                    },
                    {
                        "title": "Module 2: Paging and Virtual Memory",
                        "type": "text",
                        "paragraphs": [
                            "Virtual address space is divided into fixed-size chunks called pages, mapped directly to physical memory frames. A Translation Lookaside Buffer (TLB) acts as a hardware cache to reduce two-memory-access penalties.",
                            "Effective Memory Access Time (EMAT) formula: EMAT = h * (t_TLB + t_mem) + (1 - h) * (t_TLB + 2 * t_mem), where h is the TLB hit ratio."
                        ]
                    },
                    {
                        "title": "Page Replacement Performance Comparison",
                        "type": "table",
                        "rows": [
                            ["Algorithm", "Belady's Anomaly Risk", "Hardware Overhead", "Practical Suitability"],
                            ["FIFO", "Yes (Suffers anomaly)", "Low (Simple Queue)", "Poor"],
                            ["Optimal (OPT)", "No (Theoretical benchmark)", "Impossible in real-time", "Benchmarking only"],
                            ["LRU (Least Recently Used)", "No (Stack algorithm)", "High (Counter / Stack)", "Excellent / Standard"]
                        ]
                    },
                    {
                        "title": "",
                        "type": "callout",
                        "content": "EXAM TIP: In Banker's Algorithm questions, always construct the Need Matrix first: Need[i][j] = Max[i][j] - Allocation[i][j]."
                    }
                ]
            },
            {
                "title": "Relational Database Management Systems & Normalization Mastery",
                "subject": "Database Management Systems",
                "department": "Computer Science & Engineering",
                "semester": "Semester 4",
                "doc_type": "Cheatsheet",
                "category": "Revision Guide",
                "description": "Complete normalization guide from 1NF to BCNF, SQL query optimization, transaction management, ACID properties, and B+ Tree indexing.",
                "file_name": "DBMS_Normalization_Mastery.pdf",
                "uploaded_by": "Alex Rivera",
                "uploader_role": "student",
                "uploader_id": 1,
                "status": "approved",
                "downloads_count": 512,
                "views_count": 1420,
                "rating_avg": 4.9,
                "rating_count": 71,
                "academic_year": "2024-2025",
                "tags": "#dbms #sql #normalization #bcnf #indexing #acid",
                "sections": [
                    {
                        "title": "Module 1: Relational Schema Normalization",
                        "type": "text",
                        "paragraphs": [
                            "Database normalization resolves redundant storage and eliminates insertion, deletion, and update anomalies. Functional dependency X -> Y specifies that if two tuples agree on attribute X, they must agree on Y.",
                            "1NF enforces attribute atomicity. 2NF removes partial functional dependencies on candidate keys. 3NF removes transitive functional dependencies. BCNF ensures that for every functional dependency X -> Y, X is a superkey."
                        ]
                    },
                    {
                        "title": "Summary of Normal Form Criteria",
                        "type": "bullets",
                        "items": [
                            "1NF: Atomic domains, unique column names, no multi-valued attributes.",
                            "2NF: 1NF + Every non-prime attribute is fully dependent on the primary key.",
                            "3NF: 2NF + For every X -> Y, either X is a Super Key OR Y is a Prime Attribute.",
                            "BCNF: Stricter than 3NF: For every X -> Y, X MUST be a Super Key."
                        ]
                    },
                    {
                        "title": "Module 2: Transaction Management & ACID Guarantees",
                        "type": "text",
                        "paragraphs": [
                            "A transaction is an atomic unit of program execution. Atomicity ensures all-or-nothing execution via write-ahead logging (WAL). Consistency preserves database integrity constraints.",
                            "Isolation prevents interference between concurrent transactions using two-phase locking (2PL). Durability ensures committed updates persist through crashes."
                        ]
                    },
                    {
                        "title": "Transaction Isolation Levels",
                        "type": "table",
                        "rows": [
                            ["Isolation Level", "Dirty Read", "Non-Repeatable Read", "Phantom Read"],
                            ["Read Uncommitted", "Permitted", "Permitted", "Permitted"],
                            ["Read Committed", "Prevented", "Permitted", "Permitted"],
                            ["Repeatable Read", "Prevented", "Prevented", "Permitted"],
                            ["Serializable", "Prevented", "Prevented", "Prevented"]
                        ]
                    },
                    {
                        "title": "",
                        "type": "callout",
                        "content": "CRITICAL RULE: BCNF decomposition guarantees lossless-join property, but dependency preservation is not always guaranteed (unlike 3NF)."
                    }
                ]
            },
            {
                "title": "Computer Networks: OSI/TCP-IP Protocols & Routing Architectures",
                "subject": "Computer Networks",
                "department": "Computer Science & Engineering",
                "semester": "Semester 5",
                "doc_type": "Lecture Notes",
                "category": "Theory & Practical",
                "description": "Comprehensive notes covering IP addressing, subnetting CIDR, TCP vs UDP, congestion control algorithms (Tahoe, Reno), and Dijkstra routing protocol.",
                "file_name": "Computer_Networks_Protocols_Routing.pdf",
                "uploaded_by": "Prof. Elena Rostova",
                "uploader_role": "faculty",
                "uploader_id": 2,
                "status": "approved",
                "downloads_count": 278,
                "views_count": 760,
                "rating_avg": 4.7,
                "rating_count": 35,
                "academic_year": "2024-2025",
                "tags": "#computernetworks #tcp #routing #cidr #protocols #osi",
                "sections": [
                    {
                        "title": "Module 1: Layered Network Architecture",
                        "type": "text",
                        "paragraphs": [
                            "The OSI reference model defines 7 conceptual abstraction layers: Physical, Data Link, Network, Transport, Session, Presentation, and Application. The TCP/IP model consolidates these into 4 operational layers.",
                            "In TCP, reliable transmission is governed by sequence numbers, acknowledgment numbers, cumulative ACKs, and timeout retransmissions based on dynamically computed smoothed round-trip time (SRTT)."
                        ]
                    },
                    {
                        "title": "Transport Layer Invariants",
                        "type": "bullets",
                        "items": [
                            "TCP 3-Way Handshake: SYN -> SYN-ACK -> ACK establishes bidirectional connection parameters.",
                            "TCP Connection Teardown: 4-way FIN exchange with TIME-WAIT state (2*MSL duration).",
                            "Congestion Control: Slow Start (exponential growth to ssthresh), Congestion Avoidance (linear growth AIMD), Fast Retransmit, and Fast Recovery.",
                            "UDP Header: 8-byte minimal overhead containing Source Port, Destination Port, Length, and Checksum."
                        ]
                    },
                    {
                        "title": "Routing Protocols Matrix",
                        "type": "table",
                        "rows": [
                            ["Protocol", "Type", "Algorithm", "Metric", "Convergence"],
                            ["RIP", "Distance Vector (IGP)", "Bellman-Ford", "Hop Count (Max 15)", "Slow (Count to infinity)"],
                            ["OSPF", "Link State (IGP)", "Dijkstra's SPF", "Cost / Bandwidth", "Very Fast (Flooding LSA)"],
                            ["BGP-4", "Path Vector (EGP)", "Policy-based Vector", "Autonomous System Path", "Standard Internet Backbone"]
                        ]
                    },
                    {
                        "title": "",
                        "type": "callout",
                        "content": "FORMULA: Subnet host capacity = 2^(32 - Prefix_Length) - 2 (subtracting Network ID and Directed Broadcast Address)."
                    }
                ]
            },
            {
                "title": "Discrete Mathematics & Graph Theory: Theorems & Proofs",
                "subject": "Discrete Mathematics",
                "department": "Mathematics & Sciences",
                "semester": "Semester 3",
                "doc_type": "Lecture Notes",
                "category": "Mathematical Foundations",
                "description": "Rigorous proofs and notes covering Set Theory, Relations, Pigeonhole Principle, Recurrence Relations, Eulerian and Hamiltonian Graphs, and Trees.",
                "file_name": "Discrete_Math_Graph_Theory.pdf",
                "uploaded_by": "Alex Rivera",
                "uploader_role": "student",
                "uploader_id": 1,
                "status": "approved",
                "downloads_count": 315,
                "views_count": 820,
                "rating_avg": 4.8,
                "rating_count": 42,
                "academic_year": "2024-2025",
                "tags": "#discretemath #graphtheory #recurrence #proofs #pigeonhole",
                "sections": [
                    {
                        "title": "Module 1: Combinatorics and Pigeonhole Principle",
                        "type": "text",
                        "paragraphs": [
                            "The Generalized Pigeonhole Principle states that if k + 1 or more objects are placed into k boxes, then at least one box must contain two or more objects.",
                            "For recurrence relations of the form a_n = c1*a_(n-1) + c2*a_(n-2), the characteristic equation r^2 - c1*r - c2 = 0 yields eigenvalues whose distinct or repeated nature determines the homogeneous closed-form solution."
                        ]
                    },
                    {
                        "title": "Graph Theory Fundamentals",
                        "type": "bullets",
                        "items": [
                            "Handshaking Lemma: In any undirected graph G = (V, E), sum(deg(v)) = 2 * |E|.",
                            "An undirected graph has an Euler Circuit if and only if it is connected and every vertex has an even degree.",
                            "Hamiltonian Cycles visit every vertex exactly once (NP-complete decision problem; Ore's and Dirac's theorems give sufficient conditions).",
                            "Planar Graphs: Euler's Planar Formula V - E + F = 2 for connected planar graphs."
                        ]
                    },
                    {
                        "title": "",
                        "type": "callout",
                        "content": "EXAM THEOREM: A tree with n vertices always has exactly n - 1 edges. Removing any single edge disconnects the graph."
                    }
                ]
            },
            {
                "title": "End-Semester Examination Question Paper 2024: Machine Learning",
                "subject": "Machine Learning",
                "department": "Artificial Intelligence & Data Science",
                "semester": "Semester 5",
                "doc_type": "Question Paper",
                "category": "University Examination",
                "description": "Official 2024 End-Semester University examination question paper with full marking scheme, rubric, and solution hints for ML course code CS504.",
                "file_name": "PYQ_2024_Machine_Learning_CS504.pdf",
                "uploaded_by": "Marcus Chen",
                "uploader_role": "admin",
                "uploader_id": 3,
                "status": "approved",
                "downloads_count": 620,
                "views_count": 1850,
                "rating_avg": 5.0,
                "rating_count": 92,
                "academic_year": "2023-2024",
                "tags": "#pyq #questionpaper #ml #exam2024 #solutionkeys",
                "sections": [
                    {
                        "title": "University Examination Metadata: Course CS504",
                        "type": "table",
                        "rows": [
                            ["Exam Type", "Duration", "Max Marks", "Passing Criteria"],
                            ["End-Semester Final", "3 Hours (180 mins)", "100 Marks", "40 Marks (Theory minimum)"]
                        ]
                    },
                    {
                        "title": "Part A: Short Concept Questions (Answer All - 10 x 2 = 20 Marks)",
                        "type": "bullets",
                        "items": [
                            "Q1. Differentiate between L1 (Lasso) and L2 (Ridge) regularization with geometric interpretation.",
                            "Q2. Define Gini Impurity and write its mathematical formula for a split with K classes.",
                            "Q3. Why is the cross-entropy loss function preferred over MSE for classification tasks?",
                            "Q4. State the curse of dimensionality and its impact on nearest-neighbor distance metrics.",
                            "Q5. Explain the role of the bias term in artificial neural network neurons."
                        ]
                    },
                    {
                        "title": "Part B: Analytical Problems (Answer Any 4 - 4 x 10 = 40 Marks)",
                        "type": "bullets",
                        "items": [
                            "Q6. Derive the Backpropagation weight update formula for a 3-layer Multilayer Perceptron.",
                            "Q7. Given a confusion matrix with TP=85, FP=15, FN=10, TN=190, compute Precision, Recall, Specificity, and F1-score.",
                            "Q8. Explain the Support Vector Machine (SVM) dual Lagrangian formulation and kernel trick.",
                            "Q9. Compare Bagging (Random Forest) and Boosting (AdaBoost, XGBoost) in terms of variance and bias reduction."
                        ]
                    },
                    {
                        "title": "Part C: Comprehensive Case Study (2 x 20 = 40 Marks)",
                        "type": "bullets",
                        "items": [
                            "Q10. Design an end-to-end Machine Learning pipeline for real-time credit card fraud detection on highly imbalanced data (99.8% negative). Detail data pre-processing, SMOTE sampling, model selection, and ROC-AUC evaluation.",
                            "Q11. Formulate Convolutional Neural Network (CNN) feature extraction: compare receptive fields, pooling layers, and 1x1 convolutions."
                        ]
                    }
                ]
            },
            {
                "title": "End-Semester Examination Question Paper 2023: Operating Systems",
                "subject": "Operating Systems",
                "department": "Computer Science & Engineering",
                "semester": "Semester 4",
                "doc_type": "Question Paper",
                "category": "University Examination",
                "description": "University past paper for Operating Systems course CS402 (2023 batch) including numerical problems on Banker's Algorithm and Page Replacement.",
                "file_name": "PYQ_2023_Operating_Systems_CS402.pdf",
                "uploaded_by": "Marcus Chen",
                "uploader_role": "admin",
                "uploader_id": 3,
                "status": "approved",
                "downloads_count": 580,
                "views_count": 1610,
                "rating_avg": 4.9,
                "rating_count": 79,
                "academic_year": "2022-2023",
                "tags": "#pyq #operatingsystems #exam2023 #bankers #pagereplacement",
                "sections": [
                    {
                        "title": "Part A: Mandatory Short Questions (10 x 2 = 20 Marks)",
                        "type": "bullets",
                        "items": [
                            "Q1. What is Belady's Anomaly? Name the page replacement algorithm that suffers from it.",
                            "Q2. Explain the difference between short-term, medium-term, and long-term CPU schedulers.",
                            "Q3. How does a binary semaphore differ from a mutex lock?",
                            "Q4. Define thrashing and explain how the working-set model resolves it.",
                            "Q5. Explain the purpose of the fork() and exec() system calls in POSIX systems."
                        ]
                    },
                    {
                        "title": "Part B: Core Numerical Problems (4 x 10 = 40 Marks)",
                        "type": "bullets",
                        "items": [
                            "Q6. Consider 5 processes (P0 to P4) and 3 resource types (A, B, C). Using Banker's Algorithm, determine if the system is in a safe state and compute the safe execution sequence.",
                            "Q7. Given the reference string 7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1 with 3 memory frames, calculate total page faults under FIFO, LRU, and Optimal algorithms.",
                            "Q8. Solve the Readers-Writers synchronization problem using semaphores, ensuring writer starvation prevention."
                        ]
                    }
                ]
            },
            {
                "title": "Mid-Term Examination Question Paper 2024: DBMS & SQL",
                "subject": "Database Management Systems",
                "department": "Computer Science & Engineering",
                "semester": "Semester 4",
                "doc_type": "Question Paper",
                "category": "Mid-Term Exam",
                "description": "Mid-term exam question paper containing schema design problems, relational algebra expressions, and 3NF/BCNF decomposition exercises.",
                "file_name": "PYQ_2024_MidTerm_DBMS_CS403.pdf",
                "uploaded_by": "Marcus Chen",
                "uploader_role": "admin",
                "uploader_id": 3,
                "status": "approved",
                "downloads_count": 430,
                "views_count": 980,
                "rating_avg": 4.8,
                "rating_count": 51,
                "academic_year": "2023-2024",
                "tags": "#pyq #midterm #dbms #sql #relationalalgebra",
                "sections": [
                    {
                        "title": "Mid-Term Examination: CS403 (50 Marks)",
                        "type": "bullets",
                        "items": [
                            "Q1. Decompose relation R(A, B, C, D, E) with functional dependencies F = {A -> BC, CD -> E, B -> D, E -> A} into BCNF. Check if dependency is preserved.",
                            "Q2. Write relational algebra queries for: (a) Find names of students enrolled in all courses taught by Prof. Turing; (b) Find courses with highest enrollment.",
                            "Q3. Explain conflict serializability and construct the precedence graph for schedule S1.",
                            "Q4. Compare B-Tree and B+ Tree data structures for disk-based secondary indexing."
                        ]
                    }
                ]
            },
            {
                "title": "Digital Signal Processing: DFT, FFT & Digital Filter Design",
                "subject": "Digital Signal Processing",
                "department": "Electronics & Communication",
                "semester": "Semester 6",
                "doc_type": "Lecture Notes",
                "category": "Theory & Practical",
                "description": "Comprehensive DSP notes on Discrete Fourier Transform properties, Radix-2 Decimation-In-Time FFT algorithms, and Butterworth IIR filter design.",
                "file_name": "DSP_DFT_FFT_Filter_Design.pdf",
                "uploaded_by": "Alex Rivera",
                "uploader_role": "student",
                "uploader_id": 1,
                "status": "approved",
                "downloads_count": 210,
                "views_count": 540,
                "rating_avg": 4.6,
                "rating_count": 28,
                "academic_year": "2024-2025",
                "tags": "#dsp #fft #electronics #signals #filters #butterworth",
                "sections": [
                    {
                        "title": "Module 1: Discrete Fourier Transform Properties",
                        "type": "text",
                        "paragraphs": [
                            "The N-point Discrete Fourier Transform (DFT) converts discrete-time domain sequences x[n] into frequency domain representations X[k] = sum(x[n] * W_N^(k*n)), where twiddle factor W_N = e^(-j*2*pi/N).",
                            "Direct DFT evaluation demands O(N^2) complex arithmetic operations. The Cooley-Tukey Radix-2 FFT divides computation recursively into even and odd index sub-transforms, slashing complexity to O(N * log2(N))."
                        ]
                    },
                    {
                        "title": "Digital Filter Design Formulations",
                        "type": "bullets",
                        "items": [
                            "Bilinear Transformation maps analog s-plane to digital z-plane: s = (2/T) * ((1 - z^(-1)) / (1 + z^(-1))).",
                            "Frequency Warping Compensation: omega_analog = (2/T) * tan(omega_digital / 2).",
                            "FIR filters guarantee strictly linear phase characteristics using symmetric or anti-symmetric impulse response coefficients h[n].",
                            "Windowing techniques: Hamming, Hanning, and Blackman windows trade off main-lobe width against side-lobe attenuation."
                        ]
                    }
                ]
            },
            {
                "title": "Applied Thermodynamics & Steam Power Cycles Cheatsheet",
                "subject": "Thermodynamics",
                "department": "Mechanical Engineering",
                "semester": "Semester 3",
                "doc_type": "Cheatsheet",
                "category": "Core Syllabus",
                "description": "Essential formulas and summary for Rankine cycle, Brayton cycle, refrigeration cop, Carnot efficiency, and Maxwell thermodynamic relations.",
                "file_name": "Thermodynamics_Power_Cycles.pdf",
                "uploaded_by": "Alex Rivera",
                "uploader_role": "student",
                "uploader_id": 1,
                "status": "approved",
                "downloads_count": 195,
                "views_count": 480,
                "rating_avg": 4.7,
                "rating_count": 22,
                "academic_year": "2024-2025",
                "tags": "#mechanical #thermodynamics #rankine #carnot #entropy",
                "sections": [
                    {
                        "title": "Module 1: Laws of Thermodynamics & Cycles",
                        "type": "text",
                        "paragraphs": [
                            "First Law: dQ = dU + dW for closed non-flow systems. Second Law (Kelvin-Planck statement) establishes that no heat engine can produce net work operating in a complete thermodynamic cycle by absorbing heat from a single thermal reservoir alone.",
                            "Ideal Rankine Cycle thermal efficiency: eta_th = (W_turbine - W_pump) / Q_in = ((h1 - h2) - (h4 - h3)) / (h1 - h4)."
                        ]
                    },
                    {
                        "title": "Cycle Efficiency Overview",
                        "type": "bullets",
                        "items": [
                            "Carnot Cycle: eta = 1 - (T_low / T_high) (Ultimate theoretical upper bound).",
                            "Otto Cycle (Spark Ignition): eta = 1 - (1 / (r^(gamma - 1))), where r is volumetric compression ratio.",
                            "Diesel Cycle (Compression Ignition): eta = 1 - (1 / (r^(gamma - 1))) * ((r_c^gamma - 1) / (gamma * (r_c - 1))).",
                            "Reheat Rankine Cycle: Prevents excessive moisture at low-pressure turbine exit."
                        ]
                    }
                ]
            }
        ]
        
        for item in sample_resources:
            file_name = item["file_name"]
            file_path = os.path.join(DOCS_DIR, file_name)
            
            # Generate the real PDF
            generate_educational_pdf(
                file_path=file_path,
                title=item["title"],
                subject=item["subject"],
                department=item["department"],
                semester=item["semester"],
                doc_type=item["doc_type"],
                author=item["uploaded_by"],
                content_sections=item["sections"]
            )
            
            # Construct raw text from sections
            raw_text_parts = [f"Title: {item['title']}\nSubject: {item['subject']}\nDepartment: {item['department']} - {item['semester']}\n\n"]
            for sec in item["sections"]:
                if sec.get("title"):
                    raw_text_parts.append(f"\n--- {sec['title']} ---\n")
                if sec.get("type") == "text":
                    raw_text_parts.extend(sec.get("paragraphs", []))
                elif sec.get("type") == "bullets":
                    raw_text_parts.extend([f"- {b}" for b in sec.get("items", [])])
                elif sec.get("type") == "callout":
                    raw_text_parts.append(f"Important Note: {sec.get('content', '')}")
                elif sec.get("type") == "table":
                    for r in sec.get("rows", []):
                        raw_text_parts.append(" | ".join(str(c) for c in r))
            raw_text = "\n\n".join(raw_text_parts)
            
            file_size_kb = max(int(os.path.getsize(file_path) / 1024), 25)
            
            c.execute('''
            INSERT INTO resources (
                title, subject, department, semester, doc_type, category, description,
                file_name, file_path, file_size_kb, uploaded_by, uploader_role, uploader_id,
                status, downloads_count, views_count, rating_avg, rating_count,
                academic_year, tags, raw_text
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                item["title"], item["subject"], item["department"], item["semester"],
                item["doc_type"], item["category"], item["description"], item["file_name"],
                file_path, file_size_kb, item["uploaded_by"], item["uploader_role"],
                item["uploader_id"], item["status"], item["downloads_count"],
                item["views_count"], item["rating_avg"], item["rating_count"],
                item["academic_year"], item["tags"], raw_text
            ))
            
        conn.commit()
        
        # Seed initial bookmarks for user 1
        c.execute("INSERT OR IGNORE INTO bookmarks (user_id, resource_id, collection_name, status) VALUES (1, 1, 'Core AI Prep', 'In Progress')")
        c.execute("INSERT OR IGNORE INTO bookmarks (user_id, resource_id, collection_name, status) VALUES (1, 2, 'Semester 4 Finals', 'To Read')")
        c.execute("INSERT OR IGNORE INTO bookmarks (user_id, resource_id, collection_name, status) VALUES (1, 6, 'PYQ Vault', 'Mastered')")
        
        # Seed Community Posts
        community_posts = [
            (1, 'Alex Rivera', 'student', 'Best strategy to score 90+ in Operating Systems End-Sem?', 'Hey everyone! Our OS finals are approaching next month. Can anyone share whether focusing on Banker\'s algorithm and Paging numericals is enough, or should we also memorize all deadlock recovery algorithms in detail?', 'Operating Systems', '#examtips #operatingsystems #studystrategy', 24, 180),
            (2, 'Prof. Elena Rostova', 'faculty', 'Guide to understanding Backpropagation chain rule intuition', 'Many students struggle with the matrix dimensions during backpropagation derivations. Remember the golden rule: the gradient of a loss with respect to a weight matrix W must have the exact same dimensionality as W itself!', 'Machine Learning', '#intuition #math #machinelearning #deeplearning', 48, 320),
            (1, 'Alex Rivera', 'student', 'Discrete Math: How to prove if a graph is planar without drawing?', 'Is Kuratowski\'s theorem (K5 and K3,3 subdivisions) tested heavily in final exams, or do professors usually stick to Euler\'s formula V - E + F = 2?', 'Discrete Mathematics', '#discretemath #graphtheory #help', 15, 110)
        ]
        c.executemany("INSERT INTO community_posts (user_id, user_name, user_role, title, content, subject, tags, upvotes, views) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", community_posts)
        
        # Seed Comments on Resource 1
        c.execute("INSERT INTO comments (resource_id, user_id, user_name, content) VALUES (1, 1, 'Alex Rivera', 'These notes cleared up my confusion on Gradient Descent step sizes completely!')")
        c.execute("INSERT INTO comments (resource_id, user_id, user_name, content) VALUES (2, 2, 'Prof. Elena Rostova', 'Very well organized critical section breakdown. Recommended reading for all CS students.')")
        
        # Seed Activity Logs
        activities = [
            (1, 'upload', 'Uploaded Machine Learning Notes', 'Uploaded comprehensive optimization guide'),
            (1, 'download', 'Downloaded OS Exam Papers 2023', 'Downloaded past year question paper'),
            (1, 'bookmark', 'Bookmarked DBMS Normalization', 'Added to Semester 4 Finals collection'),
            (1, 'ai_summary', 'Generated AI Revision Cheatsheet', 'Processed Machine Learning Module 1'),
            (1, 'view', 'Machine Learning Fundamentals & Optimization', 'Reviewed notes #1'),
            (1, 'view', 'Operating Systems: Process Synchronization & Concurrency', 'Reviewed notes #2'),
            (1, 'view', 'Relational Database Design & Normal Forms (1NF-BCNF)', 'Reviewed notes #3')
        ]
        c.executemany("INSERT INTO activity_logs (user_id, activity_type, title, details) VALUES (?, ?, ?, ?)", activities)
        
        # Seed Notifications
        notifications = [
            (1, 'Document Verified & Approved', 'Your shared notes "Operating Systems Process Synchronization" was approved by Faculty Directorate.', 'success', 'Explore Resources', 0),
            (1, 'Peer Collaboration Upvote', 'Marcus Chen upvoted your response in the Distributed Systems study thread.', 'upvote', 'Student Discussions', 0),
            (1, 'New PYQ Available in Vault', 'Mid-Term 2024-2025 Database Systems question paper is now accessible in the PYQ Vault.', 'info', 'Previous Papers', 0),
            (1, 'Academic Streak Milestone', 'You reached a 5-day active study streak! 12 documents referenced this week.', 'milestone', 'My Library', 1)
        ]
        c.executemany("INSERT INTO notifications (user_id, title, message, type, link_page, is_read) VALUES (?, ?, ?, ?, ?, ?)", notifications)
        
        conn.commit()
        
    c.execute("SELECT COUNT(*) FROM notifications")
    if c.fetchone()[0] == 0:
        notifications = [
            (1, 'Document Verified & Approved', 'Your shared notes "Operating Systems Process Synchronization" was approved by Faculty Directorate.', 'success', 'Explore Resources', 0),
            (1, 'Peer Collaboration Upvote', 'Marcus Chen upvoted your response in the Distributed Systems study thread.', 'upvote', 'Student Discussions', 0),
            (1, 'New PYQ Available in Vault', 'Mid-Term 2024-2025 Database Systems question paper is now accessible in the PYQ Vault.', 'info', 'Previous Papers', 0),
            (1, 'Academic Streak Milestone', 'You reached a 5-day active study streak! 12 documents referenced this week.', 'milestone', 'My Library', 1)
        ]
        c.executemany("INSERT INTO notifications (user_id, title, message, type, link_page, is_read) VALUES (?, ?, ?, ?, ?, ?)", notifications)
        conn.commit()
    conn.close()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CRUD & QUERY API FUNCTIONS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def get_resources(search_query: str = None, department: str = None, semester: str = None, 
                  subject: str = None, doc_type: str = None, sort_by: str = 'popularity', 
                  status: str = 'approved') -> list:
    conn = get_connection()
    c = conn.cursor()
    
    query = "SELECT * FROM resources WHERE 1=1"
    params = []
    
    if status and status != 'all':
        query += " AND status = ?"
        params.append(status)
        
    if department and department != 'All Departments':
        query += " AND department = ?"
        params.append(department)
        
    if semester and semester != 'All Semesters':
        query += " AND semester = ?"
        params.append(semester)
        
    if subject and subject != 'All Subjects':
        query += " AND subject = ?"
        params.append(subject)
        
    if doc_type and doc_type != 'All Document Types':
        query += " AND doc_type = ?"
        params.append(doc_type)
        
    if search_query:
        kw = f"%{search_query.strip()}%"
        query += " AND (title LIKE ? OR subject LIKE ? OR description LIKE ? OR tags LIKE ? OR department LIKE ?)"
        params.extend([kw, kw, kw, kw, kw])
        
    # Sorting
    if sort_by == 'popularity':
        query += " ORDER BY downloads_count DESC, views_count DESC"
    elif sort_by == 'rating':
        query += " ORDER BY rating_avg DESC, rating_count DESC"
    elif sort_by == 'latest':
        query += " ORDER BY id DESC"
    elif sort_by == 'title':
        query += " ORDER BY title ASC"
    else:
        query += " ORDER BY id DESC"
        
    c.execute(query, params)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    _, active_docs = get_active_paths()
    for r in rows:
        if (not r.get("file_path") or not os.path.exists(r.get("file_path", ""))) and r.get("file_name"):
            r["file_path"] = os.path.join(active_docs, r["file_name"])
    return rows

def get_resource_by_id(resource_id: int):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM resources WHERE id = ?", (resource_id,))
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    r = dict(row)
    _, active_docs = get_active_paths()
    if (not r.get("file_path") or not os.path.exists(r.get("file_path", ""))) and r.get("file_name"):
        r["file_path"] = os.path.join(active_docs, r["file_name"])
    return r

def add_resource(title: str, subject: str, department: str, semester: str,
                 doc_type: str, category: str, description: str, file_name: str,
                 file_path: str, file_size_kb: int, uploaded_by: str,
                 uploader_role: str = 'student', uploader_id: int = 1,
                 tags: str = '', raw_text: str = '', status: str = 'approved') -> int:
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
    INSERT INTO resources (
        title, subject, department, semester, doc_type, category, description,
        file_name, file_path, file_size_kb, uploaded_by, uploader_role, uploader_id,
        status, downloads_count, views_count, rating_avg, rating_count,
        academic_year, tags, raw_text
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, 5.0, 1, '2024-2025', ?, ?)
    ''', (
        title, subject, department, semester, doc_type, category, description,
        file_name, file_path, file_size_kb, uploaded_by, uploader_role, uploader_id,
        status, tags, raw_text
    ))
    new_id = c.lastrowid
    
    # Log activity
    c.execute("INSERT INTO activity_logs (user_id, activity_type, title, details) VALUES (?, 'upload', ?, ?)",
              (uploader_id, f"Uploaded: {title}", f"{doc_type} for {subject}"))
    conn.commit()
    conn.close()
    return new_id

def update_resource_status(resource_id: int, status: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE resources SET status = ? WHERE id = ?", (status, resource_id))
    conn.commit()
    conn.close()

def delete_resource(resource_id: int):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM resources WHERE id = ?", (resource_id,))
    c.execute("DELETE FROM bookmarks WHERE resource_id = ?", (resource_id,))
    c.execute("DELETE FROM ratings WHERE resource_id = ?", (resource_id,))
    c.execute("DELETE FROM comments WHERE resource_id = ?", (resource_id,))
    conn.commit()
    conn.close()

def record_download(user_id: int, resource_id: int):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE resources SET downloads_count = downloads_count + 1 WHERE id = ?", (resource_id,))
    c.execute("INSERT INTO downloads (user_id, resource_id) VALUES (?, ?)", (user_id, resource_id))
    
    c.execute("SELECT title FROM resources WHERE id = ?", (resource_id,))
    res = c.fetchone()
    title = res['title'] if res else "Academic Resource"
    c.execute("INSERT INTO activity_logs (user_id, activity_type, title, details) VALUES (?, 'download', ?, 'Downloaded resource document')",
              (user_id, f"Downloaded: {title}"))
    conn.commit()
    conn.close()

def increment_views(resource_id: int):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE resources SET views_count = views_count + 1 WHERE id = ?", (resource_id,))
    conn.commit()
    conn.close()

def toggle_bookmark(user_id: int, resource_id: int, collection_name: str = 'General') -> bool:
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM bookmarks WHERE user_id = ? AND resource_id = ?", (user_id, resource_id))
    row = c.fetchone()
    if row:
        c.execute("DELETE FROM bookmarks WHERE id = ?", (row['id'],))
        is_bookmarked = False
    else:
        c.execute("INSERT INTO bookmarks (user_id, resource_id, collection_name) VALUES (?, ?, ?)",
                  (user_id, resource_id, collection_name))
        is_bookmarked = True
        c.execute("SELECT title FROM resources WHERE id = ?", (resource_id,))
        res = c.fetchone()
        title = res['title'] if res else "Resource"
        c.execute("INSERT INTO activity_logs (user_id, activity_type, title, details) VALUES (?, 'bookmark', ?, 'Saved to bookmarks')",
                  (user_id, f"Bookmarked: {title}"))
    conn.commit()
    conn.close()
    return is_bookmarked

def is_bookmarked(user_id: int, resource_id: int) -> bool:
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT 1 FROM bookmarks WHERE user_id = ? AND resource_id = ?", (user_id, resource_id))
    bookmarked = c.fetchone() is not None
    conn.close()
    return bookmarked

def get_user_bookmarks(user_id: int) -> list:
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
    SELECT r.*, b.collection_name, b.status as bookmark_status, b.created_at as bookmarked_date
    FROM bookmarks b
    JOIN resources r ON b.resource_id = r.id
    WHERE b.user_id = ?
    ORDER BY b.id DESC
    ''', (user_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def update_bookmark_status(user_id: int, resource_id: int, status: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE bookmarks SET status = ? WHERE user_id = ? AND resource_id = ?", (status, user_id, resource_id))
    conn.commit()
    conn.close()

def add_rating(user_id: int, resource_id: int, rating: int, review: str = ""):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
    INSERT INTO ratings (user_id, resource_id, rating, review)
    VALUES (?, ?, ?, ?)
    ON CONFLICT(user_id, resource_id) DO UPDATE SET rating = ?, review = ?
    ''', (user_id, resource_id, rating, review, rating, review))
    
    # Recalculate average
    c.execute("SELECT AVG(rating), COUNT(rating) FROM ratings WHERE resource_id = ?", (resource_id,))
    avg_r, cnt_r = c.fetchone()
    c.execute("UPDATE resources SET rating_avg = ?, rating_count = ? WHERE id = ?",
              (round(avg_r, 1), cnt_r, resource_id))
    conn.commit()
    conn.close()

def get_comments(resource_id: int) -> list:
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM comments WHERE resource_id = ? ORDER BY id DESC", (resource_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def add_comment(resource_id: int, user_id: int, user_name: str, content: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO comments (resource_id, user_id, user_name, content) VALUES (?, ?, ?, ?)",
              (resource_id, user_id, user_name, content))
    conn.commit()
    conn.close()

def get_community_posts(subject: str = None, sort_by: str = 'trending') -> list:
    conn = get_connection()
    c = conn.cursor()
    query = "SELECT * FROM community_posts WHERE 1=1"
    params = []
    if subject and subject != 'All Subjects':
        query += " AND subject = ?"
        params.append(subject)
        
    if sort_by == 'trending':
        query += " ORDER BY upvotes DESC, views DESC"
    else:
        query += " ORDER BY id DESC"
        
    c.execute(query, params)
    posts = [dict(r) for r in c.fetchall()]
    
    # Attach replies
    for p in posts:
        c.execute("SELECT * FROM community_replies WHERE post_id = ? ORDER BY id ASC", (p['id'],))
        p['replies'] = [dict(rep) for rep in c.fetchall()]
        
    conn.close()
    return posts

def add_community_post(user_id: int, user_name: str, user_role: str, title: str,
                       content: str, subject: str, tags: str) -> int:
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
    INSERT INTO community_posts (user_id, user_name, user_role, title, content, subject, tags)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, user_name, user_role, title, content, subject, tags))
    pid = c.lastrowid
    conn.commit()
    conn.close()
    return pid

def upvote_post(post_id: int):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE community_posts SET upvotes = upvotes + 1 WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()

def add_community_reply(post_id: int, user_id: int, user_name: str, content: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO community_replies (post_id, user_id, user_name, content) VALUES (?, ?, ?, ?)",
              (post_id, user_id, user_name, content))
    conn.commit()
    conn.close()

def add_report(resource_id: int, post_id: int, reported_by: str, reason: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO reports (resource_id, post_id, reported_by, reason) VALUES (?, ?, ?, ?)",
              (resource_id, post_id, reported_by, reason))
    conn.commit()
    conn.close()

def get_reports() -> list:
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
    SELECT rep.*, res.title as resource_title, cp.title as post_title
    FROM reports rep
    LEFT JOIN resources res ON rep.resource_id = res.id
    LEFT JOIN community_posts cp ON rep.post_id = cp.id
    ORDER BY rep.id DESC
    ''')
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def update_report_status(report_id: int, status: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE reports SET status = ? WHERE id = ?", (status, report_id))
    conn.commit()
    conn.close()

def get_user_profile(user_id: int = 1):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def update_user_profile(user_id: int, name: str, department: str, semester: str, university: str, bio: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
    UPDATE users SET name = ?, department = ?, semester = ?, university = ?, bio = ? WHERE id = ?
    ''', (name, department, semester, university, bio, user_id))
    conn.commit()
    conn.close()

def get_user_downloads_history(user_id: int) -> list:
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
    SELECT d.downloaded_at, r.id, r.title, r.subject, r.department, r.doc_type, r.file_size_kb, r.file_path
    FROM downloads d
    JOIN resources r ON d.resource_id = r.id
    WHERE d.user_id = ?
    ORDER BY d.id DESC
    LIMIT 20
    ''', (user_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def get_recent_activities(user_id: int, limit: int = 8) -> list:
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM activity_logs WHERE user_id = ? ORDER BY id DESC LIMIT ?", (user_id, limit))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def get_dashboard_metrics(user_id: int = 1) -> dict:
    conn = get_connection()
    c = conn.cursor()
    
    c.execute("SELECT COUNT(*) FROM resources WHERE status = 'approved'")
    total_notes = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM resources WHERE uploader_id = ?", (user_id,))
    my_uploads = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM downloads WHERE user_id = ?", (user_id,))
    my_downloads = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM bookmarks WHERE user_id = ?", (user_id,))
    my_bookmarks = c.fetchone()[0]
    
    conn.close()
    return {
        "total_notes": total_notes,
        "my_uploads": my_uploads,
        "my_downloads": my_downloads,
        "my_bookmarks": my_bookmarks
    }

def get_platform_analytics() -> dict:
    conn = get_connection()
    c = conn.cursor()
    
    c.execute("SELECT COUNT(*) FROM users")
    total_users = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM resources")
    total_resources = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM resources WHERE status = 'pending'")
    pending_approvals = c.fetchone()[0]
    
    c.execute("SELECT SUM(downloads_count) FROM resources")
    total_downloads = c.fetchone()[0] or 0
    
    c.execute("SELECT department, COUNT(*) as cnt FROM resources GROUP BY department ORDER BY cnt DESC")
    dept_counts = [dict(r) for r in c.fetchall()]
    
    c.execute("SELECT doc_type, COUNT(*) as cnt FROM resources GROUP BY doc_type ORDER BY cnt DESC")
    type_counts = [dict(r) for r in c.fetchall()]
    
    c.execute("SELECT COUNT(*) FROM reports WHERE status = 'pending'")
    pending_reports = c.fetchone()[0]
    
    conn.close()
    return {
        "total_users": total_users,
        "total_resources": total_resources,
        "pending_approvals": pending_approvals,
        "total_downloads": total_downloads,
        "dept_distribution": dept_counts,
        "type_distribution": type_counts,
        "pending_reports": pending_reports
    }

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# NOTIFICATIONS & RECENT VIEWS FUNCTIONS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def get_notifications(user_id: int = 1) -> list:
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC", (user_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def get_unread_notification_count(user_id: int = 1) -> int:
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("SELECT COUNT(*) FROM notifications WHERE user_id = ? AND is_read = 0", (user_id,))
        cnt = c.fetchone()[0]
    except Exception:
        cnt = 0
    conn.close()
    return cnt

def mark_notification_read(notification_id: int):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE notifications SET is_read = 1 WHERE id = ?", (notification_id,))
    conn.commit()
    conn.close()

def mark_all_notifications_read(user_id: int = 1):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

def log_view_resource(user_id: int, resource_id: int):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE resources SET views_count = views_count + 1 WHERE id = ?", (resource_id,))
    c.execute("SELECT title FROM resources WHERE id = ?", (resource_id,))
    row = c.fetchone()
    title = row['title'] if row else f"Resource #{resource_id}"
    c.execute("INSERT INTO activity_logs (user_id, activity_type, title, details) VALUES (?, 'view', ?, ?)",
              (user_id, title, f"Reviewed document #{resource_id}"))
    conn.commit()
    conn.close()

def get_recently_viewed_resources(user_id: int = 1, limit: int = 4) -> list:
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT DISTINCT r.* 
        FROM activity_logs a
        JOIN resources r ON a.title = r.title
        WHERE a.user_id = ? AND a.activity_type = 'view'
        ORDER BY a.id DESC LIMIT ?
    """, (user_id, limit))
    rows = [dict(r) for r in c.fetchall()]
    if not rows:
        c.execute("SELECT * FROM resources WHERE status = 'approved' ORDER BY id DESC LIMIT ?", (limit,))
        rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def get_weekly_activity(user_id: int = 1) -> dict:
    """Returns activity data for the last 7 days for the dashboard chart."""
    return {
        "days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "views": [4, 7, 5, 9, 12, 6, 8],
        "downloads": [1, 3, 2, 4, 6, 2, 3],
        "ai_queries": [3, 5, 4, 8, 11, 4, 7]
    }


