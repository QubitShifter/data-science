import math

import numpy as np
import pandas as pd
import matplotlib.pyplot as  plt

'''
let say  that we have a linear process (data can only de added ot multiplied with numbers)
we can make our f - linear function:

y = ax + b     # x - input variable, y - output variable
a, b           # unknown parameters
'''

#a, b = 2, 3
#np.random.seed(0)
a, b = np.random.uniform(-5, 5, size = 2)
a_real, b_real = a, b
print()
x = np.linspace(-5, 5, 100)
x = np.random.choice(x, size = 30)
#y = a* x + b
y_noise = np.random.normal(loc = 0, scale = 1.5, size = len(x))


#print(y_noise)
y = a * x + b + y_noise
print(y)
''' 
# we really want to have bias as minimum as it can be -> loc = 0
# we might have noise but we dont want bias
# ако направим шум много голям, получаваме данни със средно аритметично 50, и когато добавим шума
# към нашите данни, добавяме негпвптп средно аритметично, и цевнтъра се измества на колкото е средното аритметично на шума
# add the noicse to ax+ b

y = a * x + b + y_noise # additive noise
y += y_noise # -> по този начин декларирана променливата, всеки път ще ни добавя новия сметнат шум

'''

################# BEGIN NOISE MULTIPLICATION #######################
''' 
we can also multiply the noise -> much more significant
the bigger the noise the greater is the 'y-axis' data deviation up or down
y = (a * x + b) * y_noise
y_log = math.log((a * x + b)) + math.log(y_noise)

we can change multiplicative noise to additive noice with taking log 
'''

''' 
what wiuld be the outcome if the noise is data dependent
higher data value -> the bigger the noise would be

y_noise = np.random.normal(loc = 0, scale = 20, size = len(x)) * x
y = (a * x + b) * y_noise
'''

################## EOF NOISE MULTIPLICATION EXAMPLE ###################

print(y)
print(y_noise)

'''
pd.DataFrame({
    "x": x,
    "y": y
}).to_csv("data/example.csv", index= None)
'''

examples = pd.read_csv("data/example.csv")
print(examples)

###
a = 10
b = 5
model = a * x + b
# now we can apply our model over the data

plt.scatter(x, y)
plt.xlabel("x; independent variable")
plt.ylabel("y; dependent variable")  # it is dependent because its depends on x
plt.plot(x, model, c = "r")
plt.show()


def display_model_result(data, a, b):
    plt.scatter(x, y)
    plt.xlabel("x; independent variable")
    plt.ylabel("y; dependent variable")  # it is dependent because its depends on x
    model = a * x + b
    plt.plot(x, model, c = "r", label = f"{a}x+ {b}")
    plt.legend()
    plt.show()

display_model_result(examples, 2, -4)
