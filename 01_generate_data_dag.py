from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta
import os

# تحديد المسار ديناميكياً (عشان يشتغل معاك فوراً من غير ما نكتب مسار الويندوز يدوياً)
DAGS_FOLDER = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(DAGS_FOLDER)
SCRIPT_PATH = os.path.join(PROJECT_ROOT, 'scripts', 'data_generator_2.py')

default_args = {
    'owner': 'omar',
    'depends_on_past': False,
    'start_date': datetime(2026, 6, 5),
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

with DAG(
    '01_generate_data_dag',
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False,
    tags=['Credit_Risk_Project']
) as dag:

    generate_task = BashOperator(
        task_id='run_data_generator_script',
        bash_command=f'python "{SCRIPT_PATH}"' 
    )