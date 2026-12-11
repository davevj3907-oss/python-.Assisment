# Answer 4:
"""Try, Except and Finally:

We can use try, except and finally to handle file errors while writing order
 details into `orders_log.txt`."""


class DiskWriteError(Exception):
    pass

try:
    file = open("orders_log.txt", "a")
    file.write("Order completed successfully\n")

except OSError as e:
    raise DiskWriteError("Unable to write order details") from e

finally:
    if 'file' in locals() and not file.closed:
        file.close()


'''Explanation:
- Try:Contains the code that writes order details into the file.
- Except:Catches OSError and raises a custom DiskWriteError.
- Finally:Closes the file whether an error occurs or not.
Silently ignoring exceptions is dangerous in billing because order details may 
not be saved properly. This can cause incorrect billing records and payment problems. 
Therefore, errors should be reported and handled properly.'''