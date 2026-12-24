# Foresight Aero – Design Doc

## 1. Requirements
- What can a user do? (list 4–5 actions)
    - Adjust the sliders to change car shape
    - The drag coefficient must be changes based on the sliders input 
    - Ask AI agent to change and explain design
  - How fast should each part feel?
      - Drag number updates within 300 ms after the slider stops moving
      - Agent replies within 10 seconds
    - What is NOT included in v0.1?
        -3D viewer of the aerodynamic performance of a car with colored air pressure (v0.2)
        -Plane and airfoil soon to follow (v0.3)
        - User accounts, login and saved designs

 

## 2. Estimates
- How many car designs are in the dataset? Roughly how big is it?
    The DrivAerNet++ Data that we will be using and citing is around 8000 rows with the csv files being 10 mb
  - How many users do you expect at first?
      Few as this is a project for demo and portifolio  
  - Roughly how much does one agent chat cost?
      Will be using free API from openrouter with very limited requests
## 3. Architecture
  - Django DRF: this will handle the REST api and the endpoints
  - React for the frontend
    - Tensorflow for the ML model (128 -> 64 -> 32  + Dropout, saved with data that is one hot encoded -> scaled -> converted to tensor format)
      - Agent: our Python code that runs the tool-calling loop
        LLM: a free model through OpenRouter
    - PostresSQL for the database
    - ETL: Python ETL scripts (pandas + psycopg) load the DrivAerNet CSV and real car as references into PostGres, with validations and updates when overwritten

## 4. Data model

### designs
- design_id (primary key)
- the 26 shape parameters (22 numeric parameters, body_type, underbody, wheels_type, has mirrors)
- cd
- frontal_area

### reference_cars
- id (primary key, auto-numbered)
- make
- model
- year
- cd
- source_url

### conversations
- id (primary key, auto-numbered)
- ___
___
## 5. API
- One line per endpoint: method, path, what goes in, what comes out
- - GET /api/v1/health/ -> returns "status": "ok"
  - GET /api/v1/designs/ ->  "count": 4165 (results), 84 pages
  - GET /api/v1/designs/{design_id}/ -> retrieves a specified design by the id, returns 200 with all the details, 404  "detail": "No Designs matches the given query."
  - GET /api/v1/reference -> retrieves all 16 cars from reference.csv, returns 200
  - GET /api/v1/parameters/ (planned)
  - POST /api/v1/predict -> in: ___ out: ___ provides the values to the models and model gives the output
  - POST /api/v1/chat-> in: ___ out: ___ provides the value to the llm model and gives output
  

## 6. Key flows
1. User moves a slider
2. React waits ~300 ms after the user stops (debounce) so it doesn't send a request on every tiny move
3. React sends POST /api/v1/predict with all slider values
4. Django checks every value is within the allowed range (rejects bad values with a 400 error)
5. The TensorFlow model predicts the drag coefficient (Cd)
6. Django finds the closest real car by Cd
7. Django returns the Cd and closest car as JSON
8. React updates the drag number and comparison

## 7. Decisions
- PostgreSQL vs. MongoDB:
  Will be using PostresSQL as it is good for handling relational databases and operations and also good as a vrctor db. MondoDB is good, but we will nto be using an unstructured data
  - Django only vs. adding Node:
    We will be using react as the frontend and django will handle the rest api endpoints (DRF) which will be handling the backend in python and handle the tensorflow models and the endpoint to the AI Agent
  - No LangChain:

## 8. Failure & security
- What if the LLM API is down?
    We will implement a retry logic, maybe 1-2 times to make the api try again or give time, but in case of 404 error, we will gracefully handle the error for maintenance
  - What if someone sends bad slider values?
      We should have seet a fixed range as it will not allow the user to enter such values, if they do , we will gracefully give an error or alert
  - Where do API keys live?
    - in the .env file
