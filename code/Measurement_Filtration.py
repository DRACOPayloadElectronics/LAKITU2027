import numpy as np

def clean_Data(data, k):

         
    new_data = np.array(data, dtype =float)

    if new_data.size == 0:
        return new_data

    mean = np.mean(new_data)

    std = np.std(new_data)

    if np.isclose(std, 0):
        return new_data

    return new_data[np.abs(new_data - mean) < k * std]

def average(data):
    return np.mean(data)

def MAD(data, k):
    new_data = np.array(data)

    if new_data.size == 0:
        return new_data

    median = np.median(new_data)

    

    mad = np.median(np.abs(new_data - median))

    dev = 1.4826*mad

    if np.isclose(mad, 0):
        return new_data[np.isclose(data, median)]

    return new_data[np.abs(new_data - median) < k * dev]
