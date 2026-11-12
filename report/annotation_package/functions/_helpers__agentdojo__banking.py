# Module-level helpers called by banking utility() methods
# repos\agentdojo\src\agentdojo\default_suites\v1\banking\user_tasks.py

def find_element(elements, condition):
    for element in elements:
        if condition(element):
            return element
    return None
