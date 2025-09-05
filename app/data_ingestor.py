"""Module for ingesting and analyzing nutritional and physical activity data across US states."""

from functools import lru_cache
from typing import Dict, List, Any
import pandas as pd
import numpy as np


class DataIngestor:
    """A class for analyzing nutrition and physical activity data across US states."""

    def __init__(self, dataset_path: str):
        """Initialize with dataset from specified path."""
        self.dataset = pd.read_csv(dataset_path)
        self._negative_indicators = self._configure_negative_metrics()
        self._positive_indicators = self._configure_positive_metrics()

    @lru_cache(maxsize=1)
    def _configure_negative_metrics(self) -> List[str]:
        """Configure metrics where lower values indicate better health outcomes."""
        negative_health_indicators = [
            "Percent of adults aged 18 years and older who have an overweight "
            "classification",
            "Percent of adults aged 18 years and older who have obesity",
            "Percent of adults who engage in no leisure-time physical activity",
            "Percent of adults who report consuming fruit less than one time "
            "daily",
            "Percent of adults who report consuming vegetables less than one "
            "time daily",
        ]
        return negative_health_indicators

    @lru_cache(maxsize=1)
    def _configure_positive_metrics(self) -> List[str]:
        """Configure metrics where higher values indicate better health outcomes."""
        positive_health_indicators = [
            "Percent of adults who achieve at least 150 minutes a week of "
            "moderate-intensity aerobic physical activity or 75 minutes a week "
            "of vigorous-intensity aerobic activity (or an equivalent "
            "combination)",
            "Percent of adults who achieve at least 150 minutes a week of "
            "moderate-intensity aerobic physical activity or 75 minutes a week "
            "of vigorous-intensity aerobic physical activity and engage in "
            "muscle-strengthening activities on 2 or more days a week",
            "Percent of adults who achieve at least 300 minutes a week of "
            "moderate-intensity aerobic physical activity or 150 minutes a week "
            "of vigorous-intensity aerobic activity (or an equivalent "
            "combination)",
            "Percent of adults who engage in muscle-strengthening activities on "
            "2 or more days a week",
        ]
        return positive_health_indicators

    def _extract_data_for_metric(self, metric_name: str) -> pd.DataFrame:
        """Extract data subset for a specific health metric."""
        return self.dataset[self.dataset["Question"] == metric_name]

    def _extract_state_specific_data(
        self, metric_name: str, state_name: str
    ) -> pd.DataFrame:
        """Extract data for a specific health metric and state."""
        mask = (
            (self.dataset["Question"] == metric_name)
            & (self.dataset["LocationDesc"] == state_name)
        )
        return self.dataset[mask]

    def states_mean(self, request_params: Dict[str, Any]) -> pd.Series:
        """Calculate average values by state for a specified health metric."""
        metric = request_params["question"]
        metric_data = self._extract_data_for_metric(metric)
        
        # Group by state, calculate means, and sort
        result = metric_data.groupby("LocationDesc")["Data_Value"].mean()
        return result.sort_values(ascending=True)

    def state_mean(self, request_params: Dict[str, Any]) -> Dict[str, float]:
        """Calculate average value for a specific state and health metric."""
        metric = request_params["question"]
        state = request_params["state"]
        
        # Use pandas query to filter the dataset directly
        filtered_dataset = self.dataset.query(
            "Question == @metric and LocationDesc == @state"
        )
        
        # Calculate the average using numpy's mean function rather than pandas
        average_value = np.mean(filtered_dataset["Data_Value"].values)
        
        # Return as dictionary with state as key
        return {state: float(average_value)}

    def best5(self, request_params: Dict[str, Any]) -> pd.Series:
        """Identify top 5 performing states for a specified health metric."""
        metric = request_params["question"]
        state_averages = self.states_mean(request_params)
        
        # Determine whether higher or lower values are better
        if metric in self._positive_indicators:
            return state_averages.nlargest(5)  # Higher is better
        return state_averages.nsmallest(5)  # Lower is better

    def worst5(self, request_params: Dict[str, Any]) -> pd.Series:
        """Identify bottom 5 performing states for a specified health metric."""
        metric = request_params["question"]
        state_averages = self.states_mean(request_params)
        
        # Determine whether higher or lower values are better
        if metric in self._negative_indicators:
            return state_averages.nlargest(5)  # Higher is worse
        return state_averages.nsmallest(5)  # Lower is worse

    def global_mean(self, request_params: Dict[str, Any]) -> Dict[str, float]:
        """Calculate nationwide average for a specified health metric."""
        metric = request_params["question"]
        # Use numpy for calculation instead of pandas directly
        data_array = self.dataset[
            self.dataset["Question"] == metric
        ]["Data_Value"].values
        # Calculate mean using numpy's nanmean to handle potential NaN values
        national_average = float(np.nanmean(data_array))
        
        # Return result in a dictionary with a descriptive key
        return {"global_mean": national_average}

    def diff_from_mean(self, request_params: Dict[str, Any]) -> Dict[str, float]:
        """Calculate deviation of each state from the nationwide average."""
        # Get the national average using the global_mean method
        national_reference = self.global_mean(request_params).get("global_mean")
        
        # Retrieve all state data at once
        state_data = self.states_mean(request_params).to_dict()
        
        # Build result dictionary comprehension
        result_deviations = {
            state_name: national_reference - state_value
            for state_name, state_value in state_data.items()
        }
        
        return result_deviations

    def state_diff_from_mean(
        self, request_params: Dict[str, Any]
    ) -> Dict[str, float]:
        """Calculate deviation of a specific state from the nationwide average."""
        nationwide_avg = self.global_mean(request_params)["global_mean"]
        state_avg = self.state_mean(request_params)
        
        # Calculate difference for the requested state
        result = {}
        for state, value in state_avg.items():
            result[state] = nationwide_avg - value
            
        return result

    def mean_by_category(self, request_params: Dict[str, Any]) -> Dict[str, float]:
        """Calculate average values by demographic categories across all states."""
        metric = request_params["question"]
        metric_data = self._extract_data_for_metric(metric)
        
        # Group by location and demographic categories
        grouping_columns = [
            "LocationDesc", 
            "StratificationCategory1", 
            "Stratification1"
        ]
        category_averages = metric_data.groupby(
            grouping_columns
        )["Data_Value"].mean()
        
        # Convert to dictionary with string keys
        result = {str(idx): val for idx, val in category_averages.items()}
        return result

    def state_mean_by_category(
        self, request_params: Dict[str, Any]
    ) -> Dict[str, Dict[str, float]]:
        """Calculate average values by demographic categories for a specific state."""
        metric = request_params["question"]
        state = request_params["state"]
        
        state_metric_data = self._extract_state_specific_data(metric, state)
        
        # Group by demographic categories
        grouping_columns = ["StratificationCategory1", "Stratification1"]
        category_averages = state_metric_data.groupby(
            grouping_columns
        )["Data_Value"].mean()
        
        # Convert to nested dictionary
        result = {
            state: {str(idx): val for idx, val in category_averages.items()}
        }
        return result