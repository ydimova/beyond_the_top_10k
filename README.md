#  When Size Matters: A Longitudinal Analysis of Online Tracking Across the Web’s Long Tail

This repository contains code and data used for our paper titled When Size Matters: A Longitudinal Analysis of Online Tracking Across the Web’s Long Tail.

As part of our paper, we aim to release a publicly available artifact containing data on web tracking on millions of pages. 
As we can not anonymize this dataset, we are instead including a sample of our data from the top 10k most popular CrUX pages for December 2025. 

We will make the full dataset available upon publication. 
This full dataset includes a single table called 'tracking_requests' which includes 10,665,734,161 rows.
This table includes all tracking requests detected from the HTTPArchive dataset on millions of pages over the period of September 2018 until Decemeber 2025. 

Files included in this repository are: 
  - sample_10k.json: this file contains the sample of tracking data from our dataset on the top 10k most popular pages
  - queries.py: The SQL queries which we ran in BigQuery in order to extract tracking requests from HTTPArchive data, based on four different blocklists. For details, we refer to the methodology section of our paper.  
