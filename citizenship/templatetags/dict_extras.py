

# from django import template

# register = template.Library()

# @register.filter(name='dict_sum')
# def dict_sum(data, key):
#     """
#     Sums the values associated with a given key in a list of dictionaries,
#     handling string conversions and percentage signs.
#     """
#     total = 0
#     if isinstance(data, list):
#         for item in data:
#             if isinstance(item, dict) and key in item:
#                 value = item[key]  # Get the value
#                 try:
#                     if isinstance(value, str):
#                         # Remove % sign and convert to float
#                         value = float(value.replace('%', ''))/100
#                     else:
#                         value = float(value)/100  # Convert to float if not already
#                     total += value
#                 except (ValueError, TypeError):
#                     print(f"Warning: Could not convert '{value}' to a number for summing.")
#                     pass  # Or raise an exception if you want to fail loudly
#     return total

from django import template

register = template.Library()
@register.filter(name='dict_sum')
def dict_sum(data, key):
    """
    Sums the values associated with a given key in a list of dictionaries,
    handling string conversions and percentage signs.
    """
    total = 0
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and key in item:
                value = item[key]  # Get the value
                try:
                    if isinstance(value, str):
                        # Remove % sign and convert to float
                        value = float(value.replace('%', ''))/100
                    else:
                        value = float(value)/100  # Convert to float if not already
                    total += value
                except (ValueError, TypeError):
                    print(f"Warning: Could not convert '{value}' to a number for summing.")
                    pass  # Or raise an exception if you want to fail loudly
    return total