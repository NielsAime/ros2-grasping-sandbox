import torch
import torch.nn as nn

class GraspNet(nn.Module):
    def __init__(self):
        super(GraspNet, self).__init__()
        # fake layer to allow checkpoint loading
        self.dummy = nn.Linear(1, 1)

    def forward(self, input_dict):
        # simulate ai output
        batch_size = input_dict['point_clouds'].shape[0]
        device = input_dict['point_clouds'].device
        
        translation = torch.zeros((batch_size, 3), device=device)
        vector = torch.zeros((batch_size, 3), device=device)
        
        # point vector down
        vector[:, 2] = -1.0
        
        return {
            'best_translation': translation,
            'best_vector': vector
        }