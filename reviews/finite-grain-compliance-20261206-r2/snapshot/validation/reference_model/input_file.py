"""Small MOOSE input formatter; contains no constitutive model."""
def block(name,parameters):
    return '\n'.join([f'  [{name}]']+[f'    {key} = {value}' for key,value in parameters.items()]+['  []'])

def section(name,blocks):
    return f'[{name}]\n'+'\n'.join(blocks)+'\n[]\n'
