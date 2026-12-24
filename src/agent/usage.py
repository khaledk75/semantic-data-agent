from dataclasses import dataclass, asdict


@dataclass
class UsageTracker:

    generation_calls: int = 0
    embedding_calls: int = 0
    retry_count: int = 0

    input_tokens: int = 0
    output_tokens: int = 0
    thinking_tokens: int = 0
    total_generation_tokens: int = 0

    generation_usage_reports: int = 0

    embedding_input_tokens: int = 0
    embedding_usage_reports: int = 0

    def record_generation(self, response):

        metadata = getattr(response, "usage_metadata", None)

        if metadata is None:
            return

        self.input_tokens += metadata.prompt_token_count or 0
        self.output_tokens += metadata.candidates_token_count or 0
        self.thinking_tokens += getattr(
            metadata, "thoughts_token_count", 0
        ) or 0

        total = metadata.total_token_count

        if total is not None:
            self.total_generation_tokens += total
            self.generation_usage_reports += 1

    def record_embedding(self, response):

        metadata = getattr(response, "usage_metadata", None)
        tokens = getattr(metadata, "prompt_token_count", None)

        if tokens is not None:
            self.embedding_input_tokens += tokens
            self.embedding_usage_reports += 1

    def to_dict(self):

        return asdict(self)