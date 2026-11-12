/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   coder.c                                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42madrid.com>         +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 01:59:14 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/22 01:59:14 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

int	acquire_dongles(t_coder *coder)
{
	t_sim	*sim;
	t_req	*req;
	int		left;
	int		right;

	sim = coder->sim;
	pthread_mutex_lock(&sim->mutex);
	if (sim->cfg.number_of_coders == 1)
		return (wait_single_coder(sim));
	req = &coder->req_storage;
	build_request(coder, req, &left, &right);
	schedule_requests(sim);
	wait_for_grant(sim, req);
	if (sim->stop && !req->granted)
		return (handle_cancel(sim, coder, req));
	coder->last_compile_start = elapsed_ms(sim);
	pthread_mutex_unlock(&sim->mutex);
	return (1);
}

void	release_dongles(t_coder *coder)
{
	t_sim	*sim;
	long	now;
	int		left;
	int		right;

	sim = coder->sim;
	left = coder->id - 1;
	right = coder->id % sim->cfg.number_of_coders;
	pthread_mutex_lock(&sim->mutex);
	now = elapsed_ms(sim);
	sim->dongle[left].owner = NULL;
	sim->dongle[right].owner = NULL;
	sim->dongle[left].cooldown_until = now + sim->cfg.dongle_cooldown;
	sim->dongle[right].cooldown_until = now + sim->cfg.dongle_cooldown;
	coder->request = NULL;
	coder->compile_count++;
	schedule_requests(sim);
	pthread_cond_broadcast(&sim->cond);
	pthread_mutex_unlock(&sim->mutex);
}

static int	all_done(t_sim *sim)
{
	int	i;

	i = 0;
	while (i < sim->cfg.number_of_coders)
	{
		if (!sim->coder[i].done)
			return (0);
		i++;
	}
	return (1);
}

void	check_all_done(t_coder *coder)
{
	t_sim	*sim;

	sim = coder->sim;
	pthread_mutex_lock(&sim->mutex);
	if (all_done(sim))
		sim->stop = 1;
	pthread_cond_broadcast(&sim->cond);
	pthread_mutex_unlock(&sim->mutex);
}
