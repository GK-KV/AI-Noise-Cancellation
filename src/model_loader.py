
import torch
# We need to suppress the user warning from deepfilter sometimes
from df.enhance import enhance, init_df

def load_model(device="cpu"):
    print("[INFO] Loading DeepFilterNet model...")
    # init_df returns model, df_state, etc.
    model, df_state, _ = init_df()
    model = model.to(device)
    model.eval()
    print("[INFO] DeepFilterNet loaded.")
    return (model, df_state)