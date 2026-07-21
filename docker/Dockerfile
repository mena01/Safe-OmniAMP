FROM continuumio/miniconda3:24.1.2-0

# Use bash for conda
SHELL ["bash", "-lc"]

# ------------------------------------------------------------------------------
# 1. Configure conda channels
# ------------------------------------------------------------------------------
RUN conda config --add channels defaults && \
    conda config --add channels bioconda && \
    conda config --add channels conda-forge && \
    conda config --set channel_priority strict

# ------------------------------------------------------------------------------
# 2. Create separate conda environments
# ------------------------------------------------------------------------------
RUN conda create -y -n hemopi2_env python=3.10 && \
    conda create -y -n toxinpred3_env python=3.8 && \
    conda create -y -n amplify_env python=3.6 && \
    conda create -y -n macrel_env python=3.10 && \
    conda create -y -n toxipep_env python=3.8

# ------------------------------------------------------------------------------
# 3. Install HemoPI2 (+ ESM + Torch)
# ------------------------------------------------------------------------------
RUN conda run -n hemopi2_env pip install \
        scikit-learn==1.3.1 \
        pandas \
        numpy \
        torch \
        transformers && \
    conda run -n hemopi2_env pip install \
        git+https://github.com/facebookresearch/esm.git && \
    conda run -n hemopi2_env pip install hemopi2

# ------------------------------------------------------------------------------
# 4. Install ToxinPred3
# ------------------------------------------------------------------------------
RUN conda run -n toxinpred3_env pip install \
        scikit-learn==1.0.2 \
        pandas \
        numpy \
        toxinpred3

# ------------------------------------------------------------------------------
# 5. Install AMPlify
# ------------------------------------------------------------------------------
RUN conda run -n amplify_env conda install -y bioconda::amplify

# ------------------------------------------------------------------------------
# 6. Install Macrel
# ------------------------------------------------------------------------------
RUN conda run -n macrel_env conda install -y bioconda::macrel

# ------------------------------------------------------------------------------
# 7. Install ToxiPep (CPU-friendly)
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# 7. Install ToxiPep (CPU-friendly)
# ------------------------------------------------------------------------------
RUN conda run -n toxipep_env pip install \
        torch \
        numpy \
        pandas \
        rdkit-pypi \
        scikit-learn==1.0.2 && \
    git clone https://github.com/GGCL7/ToxiPep.git /opt/toxipep && \
    conda run -n toxipep_env python -c "from pathlib import Path; p = Path('/opt/toxipep/Code/predict.py'); text = p.read_text(); old = 'model.load_state_dict(torch.load(\"best_model_0.9.pth\"))'; new = 'model.load_state_dict(torch.load(\"best_model_0.9.pth\", map_location=torch.device(\"cpu\")))'; p.write_text(text.replace(old, new))"

# ------------------------------------------------------------------------------
# 8. Wrapper scripts for all tools
# ------------------------------------------------------------------------------
RUN mkdir -p /opt/wrappers && \
    printf '#!/bin/bash\nconda run -n hemopi2_env hemopi2_classification \"$@\"\n' \
        > /opt/wrappers/hemopi2_classification && chmod +x /opt/wrappers/hemopi2_classification && \
    printf '#!/bin/bash\nconda run -n toxinpred3_env toxinpred3 \"$@\"\n' \
        > /opt/wrappers/toxinpred3 && chmod +x /opt/wrappers/toxinpred3 && \
    printf '#!/bin/bash\nconda run -n amplify_env AMPlify \"$@\"\n' \
        > /opt/wrappers/AMPlify && chmod +x /opt/wrappers/AMPlify && \
    printf '#!/bin/bash\nconda run -n macrel_env macrel \"$@\"\n' \
        > /opt/wrappers/macrel && chmod +x /opt/wrappers/macrel && \
    printf '#!/bin/bash\ncd /opt/toxipep/Code\nconda run -n toxipep_env python predict.py \"$@\"\n' \
        > /opt/wrappers/toxipep_run && chmod +x /opt/wrappers/toxipep_run

ENV PATH="/opt/wrappers:${PATH}"

# ------------------------------------------------------------------------------
# 9. Working directory & entrypoint
# ------------------------------------------------------------------------------
WORKDIR /data
ENTRYPOINT ["/bin/bash"]

