
SMARTGRADEAI : AN AUTOMATED MARKING SYSTEM AND PERSONALIZED FEEDBACK USING LARGE LANGUAGE MODEL AND RETRIEVAL-AUGMENTED GENERATION

############################################################

# S E T U P

############################################################

SYSTEM REQUIREMENTS

* Python 3.x
* XAMPP
* Visual Studio Code
* Internet connection
* MySQL
* Required Python libraries

INSTALLATION

1. Install Python 3.x.

2. Install XAMPP.

3. Open the project folder using Visual Studio Code or
   another Python IDE.

4. Open the terminal in the project directory.

5. Create and activate a Python virtual environment
   if required.

6. Install the required Python libraries using:

   pip install -r requirements.txt

7. Ensure that all project files, datasets, trained model
   files and configuration files are placed in their
   respective folders.

8. Create and configure the .env file according to the
   DATABASE section below.

9. Set up the MySQL database according to the DATABASE
   section below.

10. Build the ChromaDB vector database by running:

    python src/rag/build_vector_db.py

11. Ensure that Ollama is installed and running.

12. Ensure that the required Qwen model is available:

    ollama pull qwen2.5:3b

13. Start the system using:

    python app.py

############################################################

# D A T A B A S E

############################################################

MYSQL DATABASE

The system uses MySQL as the main relational database.
XAMPP is used to run MySQL locally, while phpMyAdmin is
used to manage the database.

DATABASE CONFIGURATION

Host     : localhost
Port     : 3306
Username : root
Password : [EMPTY / DEFAULT]
Database : smartgradeai

MYSQL DATABASE SETUP

1. Open the XAMPP Control Panel.

2. Start the following services:

   * Apache
   * MySQL

3. Open phpMyAdmin using:

   http://localhost/phpmyadmin

4. Create a new database named:

   smartgradeai

5. Import the provided SQL database file into the
   "smartgradeai" database.

6. Create a .env file in the project root directory.

7. Configure the MySQL connection in the .env file:

   MYSQL_USER=root
   MYSQL_PASSWORD=
   MYSQL_HOST=localhost
   MYSQL_PORT=3306
   MYSQL_DB=smartgradeai

8. The system connects to MySQL using SQLAlchemy and
   PyMySQL.

MYSQL CONNECTION

The default database connection used by the system is:

mysql+pymysql://root:@localhost:3306/smartgradeai

IMPORTANT

* MySQL must be running in XAMPP before starting the system.
* The database name must be "smartgradeai".
* If a MySQL password is configured, update the
  MYSQL_PASSWORD value accordingly.
* The provided SQL file should be imported before running
  the system for the first time.
* Do not upload the .env file containing sensitive
  credentials to a public repository.

############################################################

# C H R O M A D B   V E C T O R   D A T A B A S E

############################################################

The system uses ChromaDB as the vector database for the
Retrieval-Augmented Generation (RAG) component.

ChromaDB stores the knowledge base used by the feedback
generation module to retrieve relevant lecture information.

The vector database is built from the processed dataset.

To create or rebuild the ChromaDB vector database, run:

python src/rag/build_vector_db.py

The ChromaDB database should be available before using
the personalized feedback generation module.

IMPORTANT

If the dataset used to build the vector database is changed,
the ChromaDB vector database should be rebuilt.

############################################################

# O L L A M A   A N D   Q W E N

############################################################

The personalized feedback module uses the Qwen 2.5 3B
large language model through Ollama.

Install Ollama and make sure it is running before using
the feedback generation module.

Download the required model using:

ollama pull qwen2.5:3b

The model is used to generate concise personalized feedback
based on the student's answer, reference answer and
retrieved lecture context.

############################################################

# H O W   T O   U S E

############################################################

STARTING THE SYSTEM

1. Start XAMPP.

2. Start Apache and MySQL.

3. Ensure that the "smartgradeai" MySQL database has been
   imported and is available in phpMyAdmin.

4. Make sure the .env file contains the correct MySQL
   configuration.

5. Open the project folder in Visual Studio Code.

6. Open the terminal in the project directory.

7. Activate the virtual environment if one is provided.

8. Ensure Ollama is running with the Qwen 2.5 3B model.

9. Run:

   python app.py

10. Open the local URL displayed in the terminal using
    a web browser.

LECTURER

1. Log in to the system as a lecturer.
   username : mizahazziati
   password : mizahazziati

2. Access the Lecturer Dashboard.

3. Manage the question bank.

4. Generate an open-ended question.

5. Select the required topic and question type.

6. Review the generated question.

7. Create or manage an assessment.

8. Select questions and assign marks.

9. Assign the assessment to students.

10. Review submitted student answers and assessment
    results.

STUDENT

1. Log in to the system as a student.

2. Access the Student Dashboard.

3. Select the assigned assessment.

4. Answer the open-ended questions.

5. Submit the assessment.

6. The system automatically calculates the similarity
   between the student answer and reference answer.

7. The system calculates the marks using the automated
   marking module.

8. The RAG component retrieves relevant lecture information.

9. The Qwen model generates personalized feedback.

10. View the marks and personalized feedback.

11. View the overall assessment feedback.

############################################################

# R A W   D A T A

############################################################

The raw dataset used in this project is provided together
with the system.

RAW DATASET

lecturenotes.xlsx

The raw dataset contains lecture-note-based information
used to prepare the data for the question generation
and knowledge retrieval components.

The dataset contains information related to the
Fundamental of Artificial Intelligence subject.

The raw dataset is processed before being used by the
system.

The processed dataset is used for preparing the data for
question generation and for building the ChromaDB
knowledge base.

############################################################

# D A T A   P R O C E S S I N G

############################################################

The raw lecture notes dataset is processed before being
used by the system.

The preprocessing stage includes cleaning and preparing
the data into a structured format suitable for model
training and knowledge retrieval.


The processed dataset is stored in the project data
directory.

The processed data is used for:

* FLAN-T5 fine-tuning
* Question generation
* ChromaDB knowledge-base construction
* System testing and evaluation

############################################################

# Q U E S T I O N   G E N E R A T I O N

############################################################

The question generation module uses a fine-tuned FLAN-T5
model to generate short and long open-ended questions.

The model was fine-tuned using the prepared lecture-note
dataset.

The trained model is stored in:

models/flan_t5

The question generation module allows lecturers to select
the required topic and question type before generating
questions.

The generated questions can be reviewed by the lecturer
before being added to an assessment.

############################################################

# M O D E L S

############################################################

The following models and technologies are used in the
SmartGradeAI system.

FLAN-T5

Used to generate open-ended questions based
on the prepared lecture-note dataset.

SBERT (all-MiniLM-L6-v2)

Used to calculate semantic similarity between the student's
answer and the reference answer for automated marking.

QWEN 2.5 3B

Used to generate concise personalized feedback by comparing
the student's answer with the reference answer and using
retrieved lecture information as supporting context.

CHROMADB

Used as the vector database for storing and retrieving
relevant knowledge from the lecture-note knowledge base.

RAG

Retrieval-Augmented Generation is used in the personalized
feedback module.

The system retrieves relevant lecture-note information
from ChromaDB and provides the retrieved context to the
Qwen model when generating personalized feedback.

############################################################

# A U T O M A T E D   M A R K I N G

############################################################

The automated marking module uses SBERT to calculate the
semantic similarity between the student's answer and the
reference answer.

The similarity score is then converted into marks according
to the marking thresholds implemented in the system.

The module is designed to evaluate the conceptual similarity
between the student's answer and the reference answer rather
than relying only on exact keyword matching.

############################################################

# P E R S O N A L I Z E D   F E E D B A C K

############################################################

The personalized feedback module uses a Retrieval-Augmented
Generation pipeline.

The process consists of:

1. The student's answer is received.

2. The reference answer is used as the primary basis for
   evaluating the student's answer.

3. ChromaDB retrieves relevant lecture-note context.

4. The retrieved context is provided to the Qwen 2.5 3B
   model.

5. Qwen generates concise personalized feedback.

The feedback focuses on the student's conceptual
understanding and identifies correctly answered, missing
or incorrectly explained concepts.

############################################################

# E V A L U A T I O N

############################################################

The system is evaluated using different metrics according
to each system component.

QUESTION GENERATION

* BLEU
* ROUGE-1
* ROUGE-2
* ROUGE-L
* BERTScore


RAG EVALUATION

The RAG component is evaluated using RAGAS.

The following metrics are used:

* Faithfulness
* Answer Relevancy
* Context Precision
* Context Recall

USABILITY EVALUATION

* System Usability Scale (SUS)

Run:

python evaluate_ragas.py

The evaluation results are saved as:

ragas_results.csv


############################################################

# P R O J E C T   F I L E S

############################################################

MAIN PROJECT FILES

app.py

Main Flask application file used to start the SmartGradeAI
web application.

generate_question.py

Generates open-ended questions using the fine-tuned
FLAN-T5 model.

generate_feedback.py

Generates personalized feedback using the RAG pipeline
and Qwen 2.5 3B model.

overall_feedback.py

Generates an overall assessment summary based on the
assessment results.

retrieve_feedback_context.py

Retrieves relevant lecture-note contexts from ChromaDB
for personalized feedback generation.

build_vector_db.py

Processes the prepared dataset and creates the ChromaDB
vector database.

evaluation.py

Stores student feedback evaluation records for RAGAS
evaluation.

evaluate_ragas.py

Evaluates the RAG component using RAGAS metrics.

requirements.txt

Contains the Python libraries required to run the system.

DATABASE FILES

smartgradeai.sql

SQL backup file containing the MySQL database structure
and data required by the system.

DATASET FILES

lecturenotes.xlsx

Raw lecture-note dataset used to prepare the data for
question generation and knowledge retrieval.

MODEL FILES

models/flan_t5

Contains the fine-tuned FLAN-T5 model used for question
generation.


############################################################

# I M P O R T A N T

############################################################

1. XAMPP Apache and MySQL services must be running before
   starting the system.

2. The MySQL database must be named "smartgradeai".

3. The provided smartgradeai.sql file should be imported
   into phpMyAdmin.

4. The .env file must contain the correct MySQL
   configuration.

5. The ChromaDB vector database must be built before using
   the personalized feedback module.

6. Ollama must be installed and running.

7. The Qwen 2.5 3B model must be available in Ollama.

8. All required Python dependencies must be installed
   using requirements.txt.

9. The fine-tuned FLAN-T5 model must be placed in the
   correct models/flan_t5 directory.

10. The system is developed primarily for open-ended
    questions in the Computer Science domain.

11. The system was developed and tested using topics from
    the Fundamental of Artificial Intelligence subject.

12. The raw dataset should be kept in its designated
    project folder and should not be modified unless the
    preprocessing and model-training pipeline is also
    updated.

############################################################

# E N D   O F   R E A D M E

############################################################