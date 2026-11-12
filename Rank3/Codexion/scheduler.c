/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   scheduler.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42madrid.com>         +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 01:10:53 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/22 01:10:53 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	left_id(t_sim *sim, int coder_index)
{
	(void)sim;
	return (coder_index);
}

static int	right_id(t_sim *sim, int coder_index)
{
	return ((coder_index + 1) % sim->cfg.number_of_coders);
}

static int	dongle_free(t_sim *sim, int index, long now)
{
	t_dongle	*dongle;

	dongle = &sim->dongle[index];
	heap_peek_valid(&dongle->queue, sim);
	return (!dongle->owner && dongle->cooldown_until <= now);
}

static int	can_grant(t_sim *sim, t_req *req, long now)
{
	int	left;
	int	right;

	left = left_id(sim, req->coder->id - 1);
	right = right_id(sim, req->coder->id - 1);
	if (!dongle_free(sim, left, now) || !dongle_free(sim, right, now))
		return (0);
	if (heap_peek_valid(&sim->dongle[left].queue, sim) != req)
		return (0);
	if (heap_peek_valid(&sim->dongle[right].queue, sim) != req)
		return (0);
	return (1);
}

void	schedule_requests(t_sim *sim)
{
	int		i;
	t_req	*req;
	long	now;
	int		left;
	int		right;

	now = elapsed_ms(sim);
	i = 0;
	while (i < sim->cfg.number_of_coders)
	{
		req = sim->coder[i].request;
		if (req && !req->cancelled && !req->granted && can_grant(sim, req, now))
		{
			left = left_id(sim, i);
			right = right_id(sim, i);
			heap_pop_valid(&sim->dongle[left].queue, sim);
			heap_pop_valid(&sim->dongle[right].queue, sim);
			sim->dongle[left].owner = req->coder;
			sim->dongle[right].owner = req->coder;
			req->granted = 1;
			pthread_cond_broadcast(&sim->cond);
		}
		i++;
	}
}
