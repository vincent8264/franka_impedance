"""Bounded grasp-and-lift rewards, one scalar per environment."""

import torch
from isaaclab.utils.math import quat_apply


def _vertical_factor(xy_drift, ee_pose_b, xy_speed=None):
    if xy_drift is None or ee_pose_b is None:
        return 1.0
    local_z = ee_pose_b.new_tensor((0.0, 0.0, 1.0)).expand(ee_pose_b.shape[0], 3)
    ee_z = quat_apply(ee_pose_b[:, 3:7], local_z)
    align_down = (-ee_z[:, 2]).clamp(0.0, 1.0)
    pos_tight = torch.exp(-((xy_drift / 0.025) ** 2))
    vel_tight = 1.0 if xy_speed is None else torch.exp(-((xy_speed / 0.08) ** 2))
    vertical_score = pos_tight * vel_tight * (align_down**2)
    return 0.10 + 0.90 * vertical_score


def grasp_reward_terms(
    distance,
    clearance,
    actions,
    grasped=None,
    pad_dist=None,
    ee_pose_b=None,
    gripper_width=None,
    left_contact=None,
    right_contact=None,
    xy_drift=None,
    xy_speed=None,
):
    if pad_dist is not None and ee_pose_b is not None:
        local_z = ee_pose_b.new_tensor((0.0, 0.0, 1.0)).expand(ee_pose_b.shape[0], 3)
        ee_z = quat_apply(ee_pose_b[:, 3:7], local_z)
        align_down = (-ee_z[:, 2]).clamp(0.0, 1.0)
        dist_score = 0.5 * torch.exp(-pad_dist / 0.20) + 0.5 * torch.exp(
            -pad_dist / 0.04
        )
        reach = 0.45 * dist_score * (0.20 + 0.80 * align_down)
        if grasped is not None:
            reach = torch.where(grasped, reach.new_full(reach.shape, 0.45), reach)
        close_cmd = (-actions[:, 7]).clamp(0.0, 1.0)
        close_zone = torch.exp(-((pad_dist / 0.030) ** 2)) * (align_down**2)
        if gripper_width is not None:
            open_frac = (gripper_width / 0.08).clamp(0.0, 1.0)
            gripper_shaping = (
                0.10 * open_frac * (1.0 - close_zone) + 0.60 * close_cmd * close_zone
            )
            reach = reach + gripper_shaping
    else:
        close_cmd = 1.0
        reach = 0.05 * torch.exp(-distance / 0.25)

    if pad_dist is not None:
        v_factor = _vertical_factor(xy_drift, ee_pose_b, xy_speed)
        lift_progress = (clearance / 0.16).clamp(0.0, 1.0)
        above_bonus = 1.50 * (clearance >= 0.105).float()
        lift = (5.00 * lift_progress + above_bonus) * v_factor
        if grasped is None:
            lift *= 0.1
            contact = 0.0
        else:
            lift *= grasped.float() * close_cmd
            raw_contact = 0.80 * grasped.float()
            if left_contact is not None and right_contact is not None:
                raw_contact = raw_contact + 0.20 * (
                    (left_contact > 0.2).float() + (right_contact > 0.2).float()
                )
            contact = raw_contact * close_cmd
        action_cost = 0.0005 * actions.square().mean(dim=-1)
    else:
        lift = 0.15 * (clearance / 0.10).clamp(0.0, 1.0)
        if grasped is None:
            lift *= 0.1
            contact = 0.0
        else:
            lift *= grasped
            contact = 0.05 * grasped.float()
        action_cost = 0.002 * actions.square().mean(dim=-1)
    return reach, contact, lift, action_cost


def grasp_reward(
    distance,
    clearance,
    actions,
    completion,
    step_dt,
    grasped=None,
    pad_dist=None,
    ee_pose_b=None,
    gripper_width=None,
    left_contact=None,
    right_contact=None,
    xy_drift=None,
    xy_speed=None,
):
    reach, contact, lift, action_cost = grasp_reward_terms(
        distance,
        clearance,
        actions,
        grasped,
        pad_dist,
        ee_pose_b,
        gripper_width,
        left_contact,
        right_contact,
        xy_drift,
        xy_speed,
    )
    if pad_dist is not None:
        v_factor = _vertical_factor(xy_drift, ee_pose_b, xy_speed)
        return (reach + contact + lift - action_cost) + (
            150.0 * v_factor
        ) * completion.float()
    return step_dt * (reach + contact + lift - action_cost) + 0.5 * completion.float()
