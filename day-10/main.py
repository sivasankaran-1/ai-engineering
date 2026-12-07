from pydantic import BaseModel
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr

app = FastAPI(
    title="Customer managment api",
    description="A beginner REST API using FastAPI",
    version='1.0.1'
    
)

@app.get('/customers')
def get_customers():
    return {"message": "hello"}

@app.get('/customers/{customer_id}')
def get_customer(customer_id: int):
    return {"customer_id": customer_id}



class CustomerCreate(BaseModel):
    name: str
    age: int
    email: EmailStr

class CustomerUpdate(BaseModel):
      name: str
      age: int
      email: EmailStr

class CustomerPatch(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    monthly_charges: float | None = None

@app.get('/customers')
def create_customer(customer: CustomerCreate):
    return {"message": "hello", "data": customer}

@app.put('/customers')
def create_customer(customer: CustomerUpdate):
    return {"message": "hello", "data": customer}

# -----------------------------------------
# In-memory database
# -----------------------------------------
customers = {
    1: {
        "id": 1,
        "name": "Arun",
        "email": "arun@example.com",
        "monthly_charges": 1200.0,
    },
    2: {
        "id": 2,
        "name": "Priya",
        "email": "priya@example.com",
        "monthly_charges": 800.0,
    },
}
next_customer_id = 3

# -----------------------------------------
# GET: Health check
# -----------------------------------------

@app.get('/')
async def home():
    return {
          "message": "Customer API is running"
    }

@app.get("/health")
async def health_check():

    return {
        "status": "healthy"
    }    

# -----------------------------------------
# GET: All customers
# -----------------------------------------

@app.get('/customers')
async def get_customers(
    limit = 10,
    min_charges: float | None = None,

):
    result = list(customers.values()) 

    if min_charges is not None:

        result = [
            customer
            for customer in result
            if customer["monthly_charges"] >= min_charges
        ]

    return result[:limit]

# -----------------------------------------
# GET: One customer
# -----------------------------------------
@app.get('/customers/{customer_id}')
def get_single_customer(customer_id: int):
    customer = customers.get(customer_id)
    if customer is None:
         raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )
    return customer

# -----------------------------------------
# POST: Create customer
# -------

@app.post(
    "/customers",
    status_code=status.HTTP_201_CREATED,
)
async def create_customer(customer: CustomerCreate):

    global next_customer_id

    new_customer = {
        "id": next_customer_id,
        **customer.model_dump(),
    }
    customers[next_customer_id] = new_customer
    next_customer_id += 1

    return new_customer

# -----------------------------------------
# PUT: Replace customer
# -----------------------------------------

@app.put("/customers/{customer_id}")
async def replace_customer(
    customer_id: int,
    customer: CustomerUpdate,
):

    if customer_id not in customers:

        raise HTTPException(
            status_code=404,
            detail="Customer not found",
        )

    updated_customer = {
        "id": customer_id,
        **customer.model_dump(),
    }

    customers[customer_id] = updated_customer

    return updated_customer

# -----------------------------------------
# PATCH: Partial update
# -----------------------------------------

@app.patch("/customers/{customer_id}")
async def update_customer(
    customer_id: int,
    customer: CustomerPatch,
):

    existing_customer = customers.get(customer_id)

    if existing_customer is None:

        raise HTTPException(
            status_code=404,
            detail="Customer not found",
        )

    updates = customer.model_dump(
        exclude_unset=True
    )

    existing_customer.update(updates)

    return existing_customer

# -----------------------------------------
# DELETE: Customer
# -----------------------------------------

@app.delete(
    "/customers/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_customer(customer_id: int):

    if customer_id not in customers:

        raise HTTPException(
            status_code=404,
            detail="Customer not found",
        )

    del customers[customer_id]

    return None

