*This activity has been created as part of the 42 curriculum by lulauren.*

# Description

# Instructions

# Algorithm explanation

# Design decisions

# Performance analysis

# Challenges faced

# Testing strategy

# Example usage

# Resources

Constrain decoding :

https://medium.com/@albersj66/part-6-implementing-constrained-decoding-for-phi-3-vision-2c72a1be6a17
https://dev.to/nareshnishad/day-40-constrained-decoding-with-llms-4368
https://www.aidancooper.co.uk/constrained-decoding/
https://medium.com/@hallilseddik/this-project-was-developed-as-part-of-the-42-curriculum-call-me-maybe-project-cbc6c47095b3
https://github.com/mirr-x/42-call_me_maybe
https://github.com/multitudes/Call-Me-Maybe/blob/dev/src/utils.py
https://github.com/ayfadli/Call-Me-Maybe/blob/main/src/vocab_parser.py


# Notes

Token, is the basic unit of text that llm reads, processes and generates.

Logits, are the raw unnormalized predictions produced by a llm. Representing the likelihood of a token being the next in a sequence based on the input context. Since these logits are not yet transformed into probabilities they serve as the input data for the sampling methods that decide which token to select as the next word in the sequence.

Constrained decoding, is a llm technique that restricts next-token selection at every step so the output always follows a formal rule, such as a JSON schema, regular expression or contex-free grammar. Instead of relying on prompts, it masks out invalid tokens before sampling.

LLM prompt processing, is the inference stage where a model reads your input prompt, builds an internal representation of its meaning, and prepares to generate a response. Also known as the prefill or context phase, it runs before the model predicts the 

LLM attention, is a mechanism that lets each token weigh how relevent every other token in a sequence is when building its contextual representation.

JSON, is a lightweight, language-independent text format for storing and exchanging structured data.

NOTES CALL-ME-MAYBE:

vocab file:
    Recover from model.get_path_to_vocab_file() (json file)
    clean of all non-printable keys and values
    optional: replace first-hand Ġ to space

actual prompt:
    Give out context
    list all available functions with their detail (remove all spaces related to JSON syntax)
    ask for a JSON correct output
    give out user's prompt
    ask for "assistant response:"

output:
    Start string with `{"name":"`
    wait for a " and search for an available function name
    rewrite start of generated tokens to {"name":"function"` then `,"parameters":{` and '}}' if there are none
    *-> write the parameter's name directly "name": and add a " if expecting a string
    expect a value from the prompt based on the known parameter type
    wait for `}` or `,` or `"}` `",` if the argument is a string and loop through until no parameters are left ->*