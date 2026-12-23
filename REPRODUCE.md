# Reproduction and scope

This package preserves the public mathematical note (Storage_chronology.md) and fast-proof appendix; paper.md combines them into a single provisional discussion manuscript. The source and scripts were publicly posted at https://gist.github.com/vkascheev/d437d4fe077277dbfe4995cf7f90f544 . Run in Python 3.10 or newer with no optional dependencies:

    python -B validate.py
    python -B review_oracle.py
    python -B test_fast.py
    python -B review_fast_check.py

Fresh local replay: 6,084 instances / 85,401 orders; 800 exact envelope evaluations; separate oracle 132,128 orders; rotation 13,568 outputs; 3,380 groups / 13,280 pivot minima. No mismatches. These are computational checks by AI agents, not proof of historical priority or human peer review. The manuscript covers the public common-retention fast method and mixed-retention reference method, not the later independently checked but not yet public extension in chronology/general. No weather data or unpublished agent records are included.
