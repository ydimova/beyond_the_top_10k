#  Beyond the Top 10k: A Longitudinal Study of Online Tracking and Blocklists Across the Web’s Long Tail

This repository contains code and data used for our paper titled Beyond the Top 10k: A Longitudinal Analysis of Online Tracking Across the Web’s Long Tail.

As part of our paper, we aim to release a publicly available artifact containing data on web tracking on millions of pages. 
As we can not anonymize this dataset, we are instead including a sample of our data from the top 10k most popular CrUX pages for March 2026. 
We will make the full dataset available upon publication and we will continue to maintain it.

This full dataset includes a single table called 'tracking_requests' which includes 10,665,734,161 rows.
This table includes all tracking requests on millions of pages, with 4 snapshots per year in our historical analysis starting from March 2021.

Files included in this repository are: 
  - sample_10k_2026-03-01.json: this file contains the sample of tracking data from our dataset on the top 10k most popular pages
  - automate_pipeline: contains the code which we used for our analysis. The SQL queries which we ran in BigQuery in order to extract tracking requests from HTTPArchive data, based on four different blocklists. For details, we refer to the methodology section of our paper. Some information has been removed from the code for
    anonymization reasons, therefore the code cannot be executed as is.
  - domains-entities-mapping.csv: Contains the mapping between domains and corresponding entities/organizations owning them, based on data from Disconnect and WhoTracksMe (section 6.3)
  - survey: contains the codebook and the sheet with the results from coding with 2 independent coders (Section 2)
  - domains mapping: contains the codebook and the sheet with results from coding the domains to whether they are tracking-related or not (section 6.2)
