import sys
import os
from app.data_ingestor import DataIngestor
import unittest 
import pandas as pd
import json
from unittest.mock import patch, MagicMock, Mock
import numpy as np
from flask import Flask

class TestWebserver(unittest.TestCase):
    
    def setUp(self):
        """Set up test environment before each test"""
        # Create a small test dataset
        test_data = [
            {
                "Question": "Percent of adults aged 18 years and older who have an overweight classification",
                "LocationDesc": "Wisconsin", 
                "StratificationCategory1": "Age (years)", 
                "Stratification1": "18 - 24",
                "Data_Value": 26.5
            },
            {
                "Question": "Percent of adults aged 18 years and older who have an overweight classification",
                "LocationDesc": "Wisconsin", 
                "StratificationCategory1": "Age (years)", 
                "Stratification1": "35 - 44",
                "Data_Value": 30.3
            },
            {
                "Question": "Percent of adults aged 18 years and older who have an overweight classification",
                "LocationDesc": "Wisconsin", 
                "StratificationCategory1": "Race/Ethnicity", 
                "Stratification1": "Hispanic",
                "Data_Value": 32.9
            },
            {
                "Question": "Percent of adults aged 18 years and older who have an overweight classification",
                "LocationDesc": "Michigan", 
                "StratificationCategory1": "Race/Ethnicity", 
                "Stratification1": "Non-Hispanic Black",
                "Data_Value": 31.0
            },
            {
                "Question": "Percent of adults aged 18 years and older who have an overweight classification",
                "LocationDesc": "Michigan", 
                "StratificationCategory1": "Race/Ethnicity", 
                "Stratification1": "American Indian/Alaska Native",
                "Data_Value": 34.5
            },
            {
                "Question": "Percent of adults aged 18 years and older who have an overweight classification",
                "LocationDesc": "Michigan", 
                "StratificationCategory1": "Race/Ethnicity", 
                "Stratification1": "Hawaiian/Pacific Islander",
                "Data_Value": 34.5
            },
            {
                "Question": "Percent of adults who achieve at least 150 minutes a week of moderate-intensity aerobic physical activity or 75 minutes a week of vigorous-intensity aerobic activity (or an equivalent combination)",
                "LocationDesc": "Washington", 
                "StratificationCategory1": "Gender", 
                "Stratification1": "Male",
                "Data_Value": 58.2
            },
            {
                "Question": "Percent of adults who achieve at least 150 minutes a week of moderate-intensity aerobic physical activity or 75 minutes a week of vigorous-intensity aerobic activity (or an equivalent combination)",
                "LocationDesc": "Washington", 
                "StratificationCategory1": "Gender", 
                "Stratification1": "Female",
                "Data_Value": 60.0
            },
            {
                "Question": "Percent of adults who achieve at least 150 minutes a week of moderate-intensity aerobic physical activity or 75 minutes a week of vigorous-intensity aerobic activity (or an equivalent combination)",
                "LocationDesc": "Texas", 
                "StratificationCategory1": "Age (years)", 
                "Stratification1": "25 - 34",
                "Data_Value": 41.0
            },
            {
                "Question": "Percent of adults who achieve at least 150 minutes a week of moderate-intensity aerobic physical activity or 75 minutes a week of vigorous-intensity aerobic activity (or an equivalent combination)",
                "LocationDesc": "Texas", 
                "StratificationCategory1": "Education", 
                "Stratification1": "College graduate",
                "Data_Value": 51.5
            },
            {
                "Question": "Percent of adults who achieve at least 150 minutes a week of moderate-intensity aerobic physical activity or 75 minutes a week of vigorous-intensity aerobic activity (or an equivalent combination)",
                "LocationDesc": "Texas", 
                "StratificationCategory1": "Income", 
                "Stratification1": "Less than $15,000",
                "Data_Value": 36.1
            },
        ]
        
        # Create test CSV
        self.test_csv_path = os.path.join(os.path.dirname(__file__), "test_data.csv")
        pd.DataFrame(test_data).to_csv(self.test_csv_path, index=False)
        
        # Initialize data ingestor with test data
        self.data_ingestor = DataIngestor(self.test_csv_path)
    
    def tearDown(self):
        """Clean up after each test"""
        # Remove the test CSV file
        if os.path.exists(self.test_csv_path):
            os.remove(self.test_csv_path)
    
    def test_states_mean(self):
        """Test the states_mean function"""
        data = {
            "question": "Percent of adults aged 18 years and older who have an overweight classification"
        }
        result = self.data_ingestor.states_mean(data)
        
        # Check if the result is a pandas Series with the expected values
        self.assertIsInstance(result, pd.Series)
        
        # Convert numpy values to Python float for proper comparison
        result_dict = {k: float(v) for k, v in result.to_dict().items()}
        
        # Use assertAlmostEqual for each value to handle float precision issues
        self.assertAlmostEqual(result_dict["Wisconsin"], 29.9, places=1)
        self.assertAlmostEqual(result_dict["Michigan"], 33.333333333333336, places=1)
    
    def test_state_mean(self):
        """Test the state_mean function for a specific state"""
        data = {
            "question": "Percent of adults aged 18 years and older who have an overweight classification",
            "state": "Wisconsin"
        }
        result = self.data_ingestor.state_mean(data)
        
        # Convert numpy values to Python float
        result = {k: float(v) for k, v in result.items()}
        
        # Check if the result is a dictionary with the expected value
        self.assertAlmostEqual(result["Wisconsin"], 29.9, places=1)
    
    def test_best5(self):
        """Test the best5 function for a question where best is max"""
        data = {
            "question": "Percent of adults who achieve at least 150 minutes a week of moderate-intensity aerobic physical activity or 75 minutes a week of vigorous-intensity aerobic activity (or an equivalent combination)"
        }
        result = self.data_ingestor.best5(data)
        
        # Convert numpy values to Python float
        result_dict = {k: float(v) for k, v in result.to_dict().items()}
        
        # Check if the result has the correct states in the right order
        self.assertAlmostEqual(result_dict["Washington"], 59.1, places=1)
        self.assertAlmostEqual(result_dict["Texas"], 42.86666666666667, places=1)
    
    def test_worst5(self):
        """Test the worst5 function for a question where worst is max"""
        data = {
            "question": "Percent of adults aged 18 years and older who have an overweight classification"
        }
        result = self.data_ingestor.worst5(data)
        
        # Convert numpy values to Python float
        result_dict = {k: float(v) for k, v in result.to_dict().items()}
        
        # Expected result: Michigan has the highest overweight values, so it's "worst"
        self.assertAlmostEqual(result_dict["Michigan"], 33.333333333333336, places=1)
        self.assertAlmostEqual(result_dict["Wisconsin"], 29.9, places=1)
    
    def test_global_mean(self):
        """Test the global_mean function"""
        data = {
            "question": "Percent of adults aged 18 years and older who have an overweight classification"
        }
        result = self.data_ingestor.global_mean(data)
        
        # Expected: average of all data values for the given question
        self.assertAlmostEqual(result["global_mean"], 31.616666666666664, places=1)
    
    def test_diff_from_mean(self):
        """Test the diff_from_mean function"""
        data = {
            "question": "Percent of adults aged 18 years and older who have an overweight classification"
        }
        result = self.data_ingestor.diff_from_mean(data)
        
        # Convert numpy values to Python float
        result = {k: float(v) for k, v in result.items()}
        
        # Expected: difference between global mean and each state's mean
        self.assertAlmostEqual(result["Wisconsin"], 1.7166666666666615, places=1)
        self.assertAlmostEqual(result["Michigan"], -1.7166666666666721, places=1)
    
    def test_state_diff_from_mean(self):
        """Test the state_diff_from_mean function"""
        data = {
            "question": "Percent of adults aged 18 years and older who have an overweight classification",
            "state": "Michigan"
        }
        result = self.data_ingestor.state_diff_from_mean(data)
        
        # Convert numpy values to Python float
        result = {k: float(v) for k, v in result.items()}
        
        # Expected: difference between global mean and Michigan's mean
        self.assertAlmostEqual(result["Michigan"], -1.7166666666666721, places=1)
    
    def test_mean_by_category(self):
        """Test the mean_by_category function"""
        data = {
            "question": "Percent of adults aged 18 years and older who have an overweight classification"
        }
        result = self.data_ingestor.mean_by_category(data)
        
        # Convert any numpy values to Python float
        result = {k: float(v) if isinstance(v, np.floating) else v for k, v in result.items()}
        
        # Expected: mean values by location, stratification category, and stratification
        expected = {
            "('Michigan', 'Race/Ethnicity', 'American Indian/Alaska Native')": 34.5,
            "('Michigan', 'Race/Ethnicity', 'Hawaiian/Pacific Islander')": 34.5,
            "('Michigan', 'Race/Ethnicity', 'Non-Hispanic Black')": 31.0,
            "('Wisconsin', 'Age (years)', '18 - 24')": 26.5,
            "('Wisconsin', 'Age (years)', '35 - 44')": 30.3,
            "('Wisconsin', 'Race/Ethnicity', 'Hispanic')": 32.9
        }
        
        # Check each value individually with assertAlmostEqual
        for key, expected_value in expected.items():
            self.assertAlmostEqual(result[key], expected_value, places=1)
    
    def test_state_mean_by_category(self):
        """Test the state_mean_by_category function"""
        data = {
            "question": "Percent of adults who achieve at least 150 minutes a week of moderate-intensity aerobic physical activity or 75 minutes a week of vigorous-intensity aerobic activity (or an equivalent combination)",
            "state": "Texas"
        }
        result = self.data_ingestor.state_mean_by_category(data)
        
        # Convert any numpy values to Python float
        for state, categories in result.items():
            result[state] = {k: float(v) if isinstance(v, np.floating) else v for k, v in categories.items()}
        
        # Expected: mean values by category for Texas
        expected = {
            "Texas": {
                "('Age (years)', '25 - 34')": 41.0,
                "('Education', 'College graduate')": 51.5,
                "('Income', 'Less than $15,000')": 36.1
            }
        }
        
        # Check each value individually with assertAlmostEqual
        for state, categories in expected.items():
            for category, expected_value in categories.items():
                self.assertAlmostEqual(result[state][category], expected_value, places=1)
    
    def test_post_endpoint(self):
        """Test post_endpoint route"""
        from app import webserver as app
        
        # Create a test client
        client = app.test_client()
        
        # Send a POST request to the endpoint
        response = client.post('/api/post_endpoint', 
                             json={"test": "data"},
                             content_type='application/json')
        
        # Check the response
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Data received')
        self.assertEqual(data['data'], {"test": "data"})
    
    def test_states_mean_endpoint(self):
        """Test states_mean_endpoint route"""
        from app import webserver as app
        
        # Create a test client
        client = app.test_client()
        
        # Mock the submit method of tasks_runner
        with patch.object(app.tasks_runner, 'submit', return_value=123):
            # Send a POST request to the endpoint
            response = client.post('/api/states_mean', 
                                 json={"question": "Percent of adults aged 18 years and older who have an overweight classification"},
                                 content_type='application/json')
            
            # Check the response
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            self.assertEqual(data['job_id'], 'job_id_123')


if __name__ == "__main__":
    unittest.main()