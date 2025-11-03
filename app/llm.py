from transformers import pipeline

class LLM:
    def __init__(self, model_name="gpt2"):
        """
        Initialize the chat model pipeline.
        """
        print(f"Loading model: {model_name} ...")
        self.pipe = pipeline(
            "text-generation",
            model=model_name,
            torch_dtype="auto",
            device_map="auto"
        )
        print("Model loaded successfully!")

    def generate(self,prompt_message, max_new_tokens=512):
        """
        Generate a response to a user message.
        """

        # Generate using the pipeline
        response = self.pipe(prompt_message, max_new_tokens=max_new_tokens)
        # The model’s reply is stored in the nested structure
        content = response[0]["generated_text"][-1]["content"]
        return content

llm_client = LLM()
if __name__ == "__main__":
    chat = LLM()
    reply = chat.generate("Who are you?")
    print("Model:", reply)
