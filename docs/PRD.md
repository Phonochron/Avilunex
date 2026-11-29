# Product requirements

## Vision and users

Give poultry operators and agribusiness analysts a way to review visible chicken counts and concentrations from still images. Give ML engineers a reproducible way to compare detectors and understand their failure modes. The portfolio objective is to demonstrate end-to-end ML engineering for poultry and agribusiness.

Manual review of crowded scenes is time-consuming. Occlusion, lighting and camera placement can make counts inconsistent. Avilunex supports image review and model evaluation.

## User stories and functional acceptance

| Module | User story | Acceptance for the future MVP |
| --- | --- | --- |
| Detection Studio | As an operator, I want to upload a still image and inspect the visible count with supporting boxes. | Accept JPEG and PNG and report invalid or oversized uploads clearly. For a successful image, render valid boxes in original-image coordinates. The displayed count equals the number of boxes meeting the chosen confidence threshold, including zero. |
| Spatial Intelligence | As an analyst, I want to see where birds are concentrated in the frame. | Place each accepted box center in exactly one grid cell. Cell totals sum to the visible count. The heatmap updates with the threshold and displays the scale and image-space units. |
| Model Intelligence Lab | As an ML engineer, I want to compare runs and inspect errors. | Show split and artifact identifiers, protocol metrics, device and latency settings, plus representative failure cases. An approved benchmark can be reproduced from its manifest. |

## Non-functional requirements

- Validate media types and decoded image dimensions. Specify and test upload limits before application release.
- Keep uploads local to request processing by default. Any retained images require an explicit retention decision.
- Support understandable errors and predictable zero-detection states. Show grid counts as text alongside colors.
- Document device, input size and timing scope for performance claims. Define a measured latency target after the baseline.
- Record the split, configuration and artifact version for every reported benchmark.

## Limits and assumptions

The first release covers still images and visible instances. Grid counts are in image space. Physical density would require camera calibration and floor-area measurements. Views with severe occlusion, novel cameras or extreme crowding can undercount. Initial assumptions about upload sizes, operator workflow and acceptable error await representative images and baseline measurements.

Video, tracking, live CCTV, disease detection, weight estimation, mortality prediction, IoT and multi-farm management are outside initial MVP scope.
