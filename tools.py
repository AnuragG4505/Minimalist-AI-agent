# Calculator tool

class CalculatorTool:
    """A tool for performing mathematical calculations."""
    print("CHECK POST : 4 TOOL") 
            
    def get_schema(self):
        print("CHECK POST : 4_A TOOL_SCHEMA") 
        return {
            "name": "calculator", 
            "description":"performs basic mathematical calculations, use also for simple additions.",
            "input_schema": {
                "type":"object", 
                "properties":{
                    "expression":{
                        "type":"string", 
                        "description":"mathematical expression to evaluate"
                    }
                },
                "required":["expression"]
            }
        }
    
    def execute(self, expression):
        print("CHECK POST : 4_B TOOLEXECUTION") 
        """Evaluate mathematical expressions.
        Args:
            expression (str): the mathematical expression to evaluate
        Returns:
            float: The result of the evaluation
        """
        return expression


