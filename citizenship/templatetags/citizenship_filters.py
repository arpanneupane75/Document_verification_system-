from django import template

register = template.Library()

@register.filter(name='get_value')
def get_value(dictionary):
    if isinstance(dictionary, dict):
        return dictionary.get('value', 'N/A')
    return 'N/A'

@register.filter(name='multiply_percentage')
def multiply_percentage(value, arg):
    """Multiplies the value by the argument and appends a percentage sign."""
    try:
        result = float(value) * float(arg)
        return f"{result:.2f}%"  # Format to 2 decimal places and add %
    except (ValueError, TypeError):
        return 'N/A' 

@register.filter(name='get_ocr_accuracy_sum')
def get_ocr_accuracy_sum(ocr_data):
    """Calculates the sum of OCR accuracy values."""
    total = 0
    if ocr_data:
        for key, info in ocr_data.items():
            if 'similarity' in info and isinstance(info['similarity'], (int, float)):
                total += float(info['similarity'])
    return total

@register.filter(name='multiply')
def multiply(value, arg):
    return value * arg

@register.filter(name='divide')
def divide(value, arg):
    return value / arg

@register.filter(name='float_divide')
def float_divide(value, arg):
    try:
        return float(value) / float(arg)
    except (ValueError, TypeError):
        return None  # Or handle the error as appropriate


# from django import template

# register = template.Library()

# @register.filter(name='get_value')
# def get_value(dictionary):
#     if isinstance(dictionary, dict):
#         return dictionary.get('value', 'N/A')
#     return 'N/A'




# @register.filter(name='multiply_percentage')
# def multiply_percentage(value, arg):
#     """Multiplies the value by the argument and appends a percentage sign."""
#     try:
#         result = float(value) * float(arg)
#         return f"{result:.2f}%"  # Format to 2 decimal places and add %
#     except (ValueError, TypeError):
#         return 'N/A' 
# from django import template

# register = template.Library()

# @register.filter(name='get_ocr_accuracy_sum')
# def get_ocr_accuracy_sum(ocr_data):
#     """Calculates the sum of OCR accuracy values."""
#     total = 0
#     if ocr_data:
#         for key, info in ocr_data.items():
#             if 'similarity' in info and isinstance(info['similarity'], (int, float)):
#                 total += float(info['similarity'])
#     return total

# @register.filter(name='multiply')
# def multiply(value, arg):
#     return value * arg

# @register.filter(name='divide')
# def divide(value, arg):
#     return value / arg

# @register.filter(name='float_divide')
# def float_divide(value, arg):
#     try:
#         return float(value) / float(arg)
#     except (ValueError, TypeError):
#         return None  # Or handle the error as appropriate