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
- 23 numeric design parameters
- body_type, underbody_type, wheels_type, has_mirrors
- Drag_Value (target), frontal area, CFD outputs (not used for training)
- split (train / val / test)

### reference_cars
- make, model, year (together = primary key)
- cd
- frontal_area
- source

### conversations
- id (primary key, auto-numbered)
- ___
___
## 5. API
- One line per endpoint: method, path, what goes in, what comes out
- - GET /api/v1/health/ -> returns "status": "ok"
  - GET /api/v1/designs/ ->  "count": 4165 (results), 50 per page
  - GET /api/v1/designs/{design_id}/ -> retrieves a specified design by the id, returns 200 with all the details, 404  "detail": "No Designs matches the given query."
  - GET /api/v1/reference/ -> 16 real cars (make, model, year, cd, frontal_area, source)
  - GET /api/v1/parameters/ -> (returns 23 sliders (name, label, min, max, default) + body types + wheel types
  - POST /api/v1/predict/ -> 23 values + body_type + wheels_type; output = cd + 3 closest_cars; errors = 400 for missing / not a number / out of range / unknown type
  - POST /api/v1/chat-> in: ___ out: ___ provides the value to the llm model and gives output
  

## 6. Key flows
1. User moves a slider
2. React waits ~300 ms after the user stops (debounce) so it doesn't send a request on every tiny move
3. React sends POST /api/v1/predict/ with all slider values
4. Django checks every value is within the allowed range (rejects bad values with a 400 error or missing values, check if the values are not a number for body_type and wheels_type)
5. The TensorFlow model predicts the drag coefficient (Cd)
6. Django finds the 3 closest cars and compares it to predicted value
7. Django returns the Cd and 3 closest cars
8. React updates the drag number and comparison

## 7. Decisions
- PostgreSQL vs. MongoDB:
  Will be using PostresSQL as it is good for handling relational databases and operations.
  - Django only vs. adding Node:
    We will be using react as the frontend and django will handle the rest api endpoints (DRF) which will be handling the backend in python and handle the tensorflow models and the endpoint to the AI Agent
  - No LangChain:

## 8. Failure & security
- What if the LLM API is down?
    429 / 5xx (rate limit or server error). sliders and predict still work without the LLM. 
  - What if someone sends bad slider values?
      The sliders limit is present on the UI, but the backend checks every request anyway and returns a 400 error listing each bad field
  - Where do API keys live?
    - in the .env file
