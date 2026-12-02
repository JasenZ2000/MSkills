from vendor_framework import Trainer, load_profile


def train(config_path):
    profile = load_profile(config_path)
    trainer = Trainer(profile)
    result = trainer.fit()
    return {"checkpoint": result.best_checkpoint, "metrics": result.metrics}
