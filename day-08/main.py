#1.1 Synchronous Python example
import time


def fetch_customer():
    print("Fetching customer...")
    time.sleep(2)
    print("Customer fetched")


def fetch_orders():
    print("Fetching orders...")
    time.sleep(2)
    print("Orders fetched")


def main():
    fetch_customer()
    fetch_orders()


main()

#Asynchronous Python example

import asyncio


async def fetch_customer():
    print("Fetching customer...")
    await asyncio.sleep(2)
    print("Customer fetched")


async def fetch_orders():
    print("Fetching orders...")
    await asyncio.sleep(2)
    print("Orders fetched")


async def main():
    await asyncio.gather(
        fetch_customer(),
        fetch_orders()
    )


asyncio.run(main())

#async await example

import asyncio


async def greet():
    return "Hello AI Engineer"


async def main():

    result = await greet()

    print(result)


asyncio.run(main())



import asyncio


async def download_file():
    print("Download started")

    await asyncio.sleep(3)

    print("Download finished")

    return "file.pdf"


async def main():

    file_name = await download_file()

    print(file_name)


asyncio.run(main())

#Running multiple operations with asyncio.gather()

import asyncio


async def fetch_profile():
    await asyncio.sleep(2)
    return "Profile data"


async def fetch_orders():
    await asyncio.sleep(3)
    return "Order data"


async def fetch_payments():
    await asyncio.sleep(1)
    return "Payment data"


async def main():

    results = await asyncio.gather(
        fetch_profile(),
        fetch_orders(),
        fetch_payments()
    )

    print(results)


asyncio.run(main())

#6. asyncio.TaskGroup: structured concurrency