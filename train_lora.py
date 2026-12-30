"""Minimal LoRA fine-tuning entry point; requires prepared JSONL data and GPU resources."""
import argparse
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
from peft import LoraConfig
from trl import SFTTrainer

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--data", required=True, help="JSONL file with a 'text' field")
    parser.add_argument("--output", default="outputs/kael-lora")
    args = parser.parse_args()
    dataset = load_dataset("json", data_files=args.data, split="train")
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(args.model)
    trainer = SFTTrainer(
        model=model, train_dataset=dataset, processing_class=tokenizer,
        peft_config=LoraConfig(r=8, lora_alpha=16, lora_dropout=0.05,
                               target_modules="all-linear", task_type="CAUSAL_LM"),
        args=TrainingArguments(output_dir=args.output, per_device_train_batch_size=1,
                               gradient_accumulation_steps=8, num_train_epochs=1,
                               learning_rate=2e-4, logging_steps=10, save_strategy="epoch"),
    )
    trainer.train()
    trainer.save_model(args.output)

if __name__ == "__main__":
    main()
